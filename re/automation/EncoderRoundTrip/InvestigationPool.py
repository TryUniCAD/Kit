import re
import sys
from pathlib import Path

from GapRepair.Run import validate_profile
from InferenceInputs import checksum, parse_metadata, read_file
from Investigator.RepairIntake import load_requests
from Investigator.Run import frozen
from Investigator.Storage import digest, read, record
from Ledger import Ledger
from Supervisor import lock
import os


KIND = "research.investigator"
POOL = "resolver"
PROGRAMME_FILES = {"ProgrammeCataloguePlan.json", "Catalogue/AuthoringPlan.json", "Catalogue/AuthoringRun.json"}


def directory(value):
    path = Path(value)
    if not path.is_absolute() or path.resolve() != path or any(
        parent.is_symlink() or parent.is_junction() for parent in (path, *path.parents)
    ):
        raise ValueError("investigation directories must be absolute and locally owned")
    return path


def authority(root, path, pin):
    raw = read_file(Path(path), 1024 * 1024)
    if checksum(pin) != digest(raw):
        raise ValueError("investigation admission bytes changed")
    value = parse_metadata(raw)
    required = {"schema", "scope", "programme", "pins", "native_root", "native_revision",
                "controller_revision", "shared_ledger", "codex_home", "authorization",
                "model", "effort", "repair_profile", "directory"}
    if set(value) != required or value["schema"] != 1 or value["scope"] != "independent_investigator":
        raise ValueError("invalid independent investigator authority")
    if set(value["pins"]) != PROGRAMME_FILES:
        raise ValueError("independent authority requires original programme and authoring pins")
    programme = directory(value["programme"])
    folder = directory(value["directory"])
    ledger = directory(value["shared_ledger"])
    auth_home = directory(value["codex_home"])
    native = directory(value["native_root"])
    if (folder.is_relative_to(programme) or programme.is_relative_to(folder)
            or folder.is_relative_to(ledger) or ledger.is_relative_to(folder)
            or not ledger.is_dir() or not auth_home.is_dir()):
        raise ValueError("investigation pool must own a separate store")
    plan = None
    for relative, expected in value["pins"].items():
        raw = read_file(programme / relative, 64 * 1024 * 1024)
        if checksum(expected) != digest(raw):
            raise ValueError("investigation programme pin changed")
        if relative == "ProgrammeCataloguePlan.json":
            plan = parse_metadata(raw)
    if plan.get("source_root") != str(native) or plan.get("source_revision") != value["native_revision"]:
        raise ValueError("investigation authority differs from the native programme")
    validate_profile(value["repair_profile"])
    if (value["model"], value["effort"]) not in {("gpt-6.2-sol", "medium"), ("gpt-6.1-terra", "low")}:
        raise ValueError("unsupported investigator model and effort")
    for revision in (value["controller_revision"], value["native_revision"]):
        if not re.fullmatch("[a-f0-9]{40}", revision):
            raise ValueError("investigation requires exact source revisions")
    frozen(root, value["controller_revision"])
    frozen(native, value["native_revision"])
    return value


def profile(value, raw, question):
    checksum(question)
    spec = parse_metadata(raw)
    for name in ("shared_ledger", "controller_revision", "native_root", "native_revision", "authorization", "model", "effort"):
        if spec.get(name) != value[name]:
            raise ValueError("investigation profile changes its admitted scope")
    destination = directory(spec["directory"])
    if destination != Path(value["directory"]) / "Questions" / question:
        raise ValueError("investigation profile requires its durable question directory")
    if spec.get("host") is not None or any(key in spec for key in ("host_sha256", "loader")):
        raise ValueError("independent investigator cannot launch CAD or renew loader allowance")
    intake = load_requests(spec.get("repairs"))
    if intake is None or not intake["pending"] or intake["profile"] != value["repair_profile"]:
        raise ValueError("investigation requires an active intake with its admitted repair profile and consent")
    if spec.get("image") != value["repair_profile"]["image"]:
        raise ValueError("investigation qualification image differs from its authority")
    return destination


def fixed(path, value):
    if path.exists():
        if read(path) != value:
            raise ValueError("investigation pool configuration changed")
    else:
        record(path, value)


class InvestigationPool:
    def __init__(self, root, admission_path, admission_sha):
        self.root = directory(root)
        self.admission_path = Path(admission_path).resolve(strict=True)
        self.admission_sha = checksum(admission_sha)
        value = authority(self.root, self.admission_path, self.admission_sha)
        self.folder = Path(value["directory"])
        self.store = self.folder / "Store"
        self.config = self.folder / "Supervisor.json"
        self.folder.mkdir(parents=True, mode=0o700, exist_ok=True)
        owner = lock(self.folder / "InvestigationPool.lock")
        try:
            registry = self.folder / "Registry.json"
            schema = self.folder / "ResultSchema.json"
            fixed(schema, {"type": "object", "required": ["status"], "properties": {"status": {"type": "string"}}})
            fixed(registry, {"runners": {KIND: {"pool": POOL, "result_schema": str(schema),
                "initial_peak_memory_mib": 256, "max_memory_mib": 1024,
                "argv": [sys.executable, "-B", str(self.root / "re/automation/EncoderRoundTrip/InvestigationWorker.py"),
                         str(self.admission_path), self.admission_sha, "{session}"]}}})
            fixed(self.config, {"controller": {"adapter": "a03", "store": str(self.store)},
                "registry": str(registry), "state": str(self.folder / "SupervisorState"),
                "pools": {POOL: {"max_sessions": 2}}, "reserved_memory_mib": 6144, "reserved_cpus": 2,
                "worker": "supervisor:investigation", "adaptive_limits": True})
            with Ledger(self.store, create=True, max_running=2):
                pass
        finally:
            os.close(owner)

    def submit(self, profile_path, profile_sha, semantic_question_key):
        value = authority(self.root, self.admission_path, self.admission_sha)
        raw = read_file(Path(profile_path), 1024 * 1024)
        if checksum(profile_sha) != digest(raw):
            raise ValueError("submitted investigation profile changed")
        destination = profile(value, raw, semantic_question_key)
        job = "investigation:" + semantic_question_key
        binding = "investigation-profile:" + profile_sha
        owner = lock(self.folder / "InvestigationPool.lock")
        try:
            fixed(self.folder / "Admissions" / (semantic_question_key + ".json"),
                  {"profile_sha256": profile_sha, "admission_sha256": self.admission_sha})
            with Ledger(self.store) as ledger:
                row = ledger.db.execute("SELECT id FROM jobs WHERE id=?", (job,)).fetchone()
                if row is None:
                    bound = ledger.bind(binding, Path(profile_path))["sha256"]
                    if bound != profile_sha:
                        raise ValueError("investigation profile changed while binding")
                    ledger.submit_many([{"id": job, "kind": KIND, "tool_version": value["controller_revision"],
                        "rule_version": "independent-investigator@1", "inputs": {"profile": binding},
                        "options": {"question": semantic_question_key, "admission_sha256": self.admission_sha},
                        "timeout_seconds": 7200, "lease_seconds": 60, "max_attempts": 2}])
                return {"job": ledger.status(job)["jobs"][0], "directory": str(destination)}
        finally:
            os.close(owner)

    def status(self):
        with Ledger(self.store) as ledger:
            return ledger.status()

    def command(self):
        return [sys.executable, "-B", str(self.root / "re/automation/Supervisor.py"),
                "--config", str(self.config), "run"]
