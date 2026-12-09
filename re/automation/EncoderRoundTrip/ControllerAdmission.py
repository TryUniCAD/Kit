import json
from pathlib import Path
import sqlite3
import os
import secrets

from Investigator.Storage import digest, git, now, read, record
from Supervisor import lock
from Processes import process_start


def publish_raw(path, raw):
    temporary = path.with_name(".Admission-" + secrets.token_hex(16))
    with temporary.open("xb") as output:
        output.write(raw)
        output.flush()
        os.fsync(output.fileno())
    os.replace(temporary, path)


def custody(directory, shared):
    for path in directory.glob("Catalogue/NativeAttempts/*/Capture/*/Attached.json"):
        owner = read(path)
        if process_start(owner["pid"], live=True) == "windows:" + str(owner["created"]):
            raise ValueError("controller admission requires confirmed native owner exit")
    fixed = {}
    for name in ("ProgrammeCataloguePlan.json", "Catalogue/AuthoringPlan.json", "Catalogue/AuthoringRun.json",
                 "Catalogue/Supervisor.json", "Catalogue/Registry.json", "Catalogue/SolidWorksHost.json"):
        path = directory / name
        if path.is_file():
            fixed[name] = digest(path.read_bytes())
    retained = {}
    for pattern in ("CatalogueChunk*Receipt.json", "CatalogueChunk*Exit.json", "RepairQueue/*.json",
                    "Catalogue/NativeAttempts/*/Capture/DesktopCheckpoints/**/*.json"):
        for path in directory.glob(pattern):
            if path.is_file():
                retained[str(path.relative_to(directory))] = digest(path.read_bytes())
    database = directory / "Catalogue/Store/ledger.sqlite3"
    jobs = []
    if database.is_file():
        with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as db:
            jobs = [list(row) for row in db.execute("SELECT id,definition_hash,state,generation,attempts,result,receipt FROM jobs ORDER BY id")]
            if any(row[2] == "running" for row in jobs):
                raise ValueError("controller admission requires drained native and decoder leases")
    requests = {str(path.relative_to(shared)): digest(path.read_bytes()) for path in shared.rglob("Request.json")}
    return {"fixed": fixed, "retained": retained, "jobs": jobs, "requests": requests}


def admit(directory, root, controller_root, plan_hash, previous, descriptor_path, descriptor_sha256):
    path = Path(descriptor_path).resolve(strict=True)
    if digest(path.read_bytes()) != descriptor_sha256:
        raise ValueError("controller admission descriptor changed")
    authority = read(path)
    required = {"schema", "plan_sha256", "previous_controller_sha256", "controller_root", "controller_revision",
                "native_root", "native_revision", "shared_ledger", "authorization", "policy"}
    if set(authority) != required or authority["schema"] != 1:
        raise ValueError("invalid controller admission fields")
    original_path = directory / "CapturePriorityController.json"
    folder = directory / "ControllerAdmissions" / descriptor_sha256
    prepared_path = folder / "Prepared.json"
    original_raw = original_path.read_bytes()
    original = json.loads(original_raw)
    if digest(original_raw) != authority["previous_controller_sha256"] and prepared_path.is_file():
        prepared = read(prepared_path)
        if original != prepared["expected_controller"]:
            raise ValueError("interrupted admission conflicts with another controller")
        original_raw = bytes.fromhex(prepared["previous_controller_hex"])
        original = json.loads(original_raw)
    expected = {**original, "controller_root": str(controller_root), "controller_revision": git(controller_root, "rev-parse", "HEAD")}
    if (authority["plan_sha256"] != plan_hash or authority["previous_controller_sha256"] != digest(original_raw)
            or any(authority[key] != expected[key] for key in ("controller_root", "controller_revision", "native_root", "native_revision"))
            or Path(authority["native_root"]).resolve() != root.resolve()
            or authority["native_revision"] != git(root, "rev-parse", "HEAD")
            or authority["policy"] != {"always_keep_useful_native_work": True}
            or not isinstance(authority["authorization"], str) or not authority["authorization"].strip()):
        raise ValueError("controller admission does not bind this checkpoint and exact source")
    control = directory / "ProgrammeCatalogueControl.json"
    if not control.is_file() or read(control).get("action") != "pause" or not previous or previous.get("status") != "paused":
        raise ValueError("controller admission requires a sealed graceful pause")
    shared = Path(authority["shared_ledger"]).resolve(strict=True)
    descriptor = lock(shared / "Repair.lock")
    try:
        before = custody(directory, shared)
        if prepared_path.exists() and read(folder / "Before.json") != before:
            raise ValueError("prepared admission checkpoint changed before recovery")
        record(folder / "Authority.json", authority)
        folder.mkdir(parents=True, mode=0o700, exist_ok=True)
        publish_raw(folder / "PreviousController.json", original_raw)
        record(folder / "Before.json", before)
        record(prepared_path, {"expected_controller": expected, "previous_controller_hex": original_raw.hex()})
        record(original_path, expected)
        after = custody(directory, shared)
        if after != before:
            publish_raw(original_path, original_raw)
            raise ValueError("checkpoint custody changed during controller admission")
        receipt = {"schema": 1, "admission_sha256": descriptor_sha256, "plan_sha256": plan_hash,
                   "controller_sha256": digest(original_path.read_bytes()), "before_sha256": digest(before),
                   "after_sha256": digest(after), "policy": authority["policy"], "admitted_at": now(),
                   "native_executor_changed": False, "completed_recaptures": 0}
        record(folder / "Receipt.json", receipt)
        record(directory / "ActiveControllerAdmission.json", receipt)
        return receipt
    finally:
        os.close(descriptor)
