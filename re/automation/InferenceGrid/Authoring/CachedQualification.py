from argparse import ArgumentParser
from contextlib import closing
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
from time import monotonic
from zipfile import BadZipFile


METADATA_LIMIT = 16 * 1024 * 1024
SOURCE_LIMIT = 128 * 1024 * 1024
ARCHIVE_LIMIT = 256 * 1024 * 1024
CONTROL_LIMIT = 64 * 1024 * 1024
EVIDENCE_LIMIT = 2 * 1024 * 1024 * 1024
FILE_LIMIT = 8192
REPLY_LIMIT = 5 * 1024 * 1024
PIN_REPLY_LIMIT = 4 * 1024 * 1024
COHORT_FILES = {
    "AuthoringPlan.json", "AuthoringRun.json", "Supervisor.json", "Registry.json",
    "SolidWorksHost.json", "AuthoringSubmissions.json",
}


def Git(root, *args, payload=None, limit=METADATA_LIMIT):
    environment = {name: value for name, value in os.environ.items() if not name.upper().startswith("GIT_")}
    environment.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    with TemporaryFile() as output:
        subprocess.run(
            ["git", "--no-replace-objects", "--no-optional-locks", "-c", "core.fsmonitor=false",
             "-C", root, *args],
            env=environment, input=payload, stdout=output, stderr=subprocess.DEVNULL,
            timeout=30, check=True,
        )
        output.seek(0)
        raw = output.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("pinned source command exceeded its byte limit")
    return raw


def CheckSelector(root, revision):
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", revision):
        raise ValueError("invalid selector revision")
    if not root.is_absolute() or root.resolve(strict=True) != root:
        raise ValueError("invalid selector checkout path")
    head, top = Git(root, "rev-parse", "HEAD", "--show-toplevel").decode("utf-8").splitlines()
    if (head != revision or Path(top).resolve(strict=True) != root
            or Git(root, "status", "--porcelain", "--untracked-files=all")):
        raise ValueError("untrusted or changed selector checkout")


def CopyPinnedSources(root, revision, subtree, destination):
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", revision):
        raise ValueError("invalid source revision")
    if not root.is_absolute() or root.resolve(strict=True) != root:
        raise ValueError("invalid pinned source checkout")
    tree = Git(root, "ls-tree", "-rlz", revision, "--", subtree)
    entries, size = [], 0
    for entry in tree.split(b"\0")[:-1]:
        descriptor, name = entry.split(b"\t", 1)
        path = PurePosixPath(name.decode("utf-8"))
        if path.suffix not in (".py", ".json"):
            continue
        if (subtree == "re/automation" and path.suffix == ".json"
                and path.name not in ("FeatureRecipeSpecs.json", "FeatureInsertRecipes.json")):
            continue
        mode, kind, identity, length = descriptor.split()
        if (kind != b"blob" or mode not in (b"100644", b"100755")
                or not path.is_relative_to(subtree)
                or ".." in path.parts or "\\" in str(path) or ":" in str(path)):
            raise ValueError("unsafe pinned source entry")
        length = int(length)
        size += length
        if length > METADATA_LIMIT or size > SOURCE_LIMIT:
            raise ValueError("pinned source tree exceeds its byte limit")
        entries.append((path, identity, length))
    if not entries:
        raise ValueError("pinned checkout lacks required source")
    payload = b"".join(identity + b"\n" for _, identity, _ in entries)
    limit = size + sum(len(identity) + 32 for _, identity, _ in entries)
    created_parents = {}
    with BytesIO(Git(root, "cat-file", "--batch", payload=payload, limit=limit)) as objects:
        for path, identity, length in entries:
            if objects.readline() != b"%s blob %d\n" % (identity, length):
                raise ValueError("pinned source object differs from its tree")
            data = objects.read(length)
            if len(data) != length or objects.read(1) != b"\n":
                raise ValueError("incomplete pinned source object")
            parent = path.parent
            target_dir = created_parents.get(parent)
            if target_dir is None:
                target_dir = destination.joinpath(*parent.parts)
                target_dir.mkdir(parents=True, exist_ok=True)
                created_parents[parent] = target_dir
            with (target_dir / path.name).open("xb") as file:
                file.write(data)


def CanonicalPath(path):
    if (not path.is_absolute() or any(":" in part or part == ".." for part in path.parts[1:])
            or path.resolve(strict=True) != path):
        raise ValueError(f"redirected qualification input: {path.name}")
    return path


def FileVersion(path, limit):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & 0x400):
        raise ValueError(f"unsafe qualification input: {path.name}")
    if info.st_size > limit:
        raise ValueError(f"qualification input exceeded its byte limit: {path.name}")
    CanonicalPath(path)
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def Absent(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return True
    return False


def BoundedEntries(path):
    CanonicalPath(path)
    with os.scandir(path) as entries:
        for count, entry in enumerate(entries, 1):
            if count > FILE_LIMIT:
                raise ValueError(f"qualification directory exceeds its entry limit: {path.name}")
            yield Path(entry.path)


class EvidencePins:
    def __init__(self):
        self.files = {}
        self.limits = {}
        self.missing = set()
        self.remaining = EVIDENCE_LIMIT
        self.payload_size = 0

    def Read(self, path, limit=METADATA_LIMIT, expected=None, *, changed="qualification evidence changed"):
        from FrozenReadiness import IsDigest
        from NativeAcceptance.Records import ReadBytes

        if expected is not None and not IsDigest(expected):
            raise ValueError(f"invalid qualification SHA-256: {path.name}")
        version = FileVersion(path, limit)
        name = str(path.resolve(strict=True))
        if name not in self.files:
            self.payload_size += len(json.dumps(name, ensure_ascii=False).encode("utf-8")) + 70
            if len(self.files) >= FILE_LIMIT or self.payload_size > PIN_REPLY_LIMIT:
                raise ValueError("qualification pin roster exceeds its limit")
        raw = ReadBytes(path, min(limit, self.remaining))
        self.remaining -= len(raw)
        actual = sha256(raw).hexdigest()
        if (FileVersion(path, limit) != version or self.files.get(name, actual) != actual
                or expected is not None and expected != actual):
            raise ValueError(f"{changed}: {path.name}")
        self.files[name] = actual
        self.limits[name] = min(self.limits.get(name, limit), limit)
        return raw

    def Recheck(self):
        for name, expected in self.files.items():
            self.Read(Path(name), self.limits[name], expected)
        if any(not Absent(path) for path in self.missing):
            raise ValueError("qualification evidence appeared during read")


def CheckFrozenInputs(db, baseline, evidence):
    from FrozenReadiness import FrozenInputs
    from OperationFields import Require
    from TrainingInventory import CheckTraining
    import VerifyRules

    record, pins = FrozenInputs(db, baseline)
    if "training_custody" in record or "training_custody_roster" in record:
        Require(callable(getattr(VerifyRules, "CheckTrainingCustody", None)),
                "pinned selector cannot verify linked training custody")
    CheckTraining(db, record)
    for name, expected in pins.items():
        try:
            evidence.Read(Path(name), ARCHIVE_LIMIT, expected)
        except ValueError as error:
            raise ValueError(f"frozen exposure input changed: {error}") from error
    VerifyRules.CheckFrozen(record)
    return record


def CandidateRows(snapshot, verdict, baseline, evidence):
    from FrozenReadiness import IsDigest, Metadata
    from OperationFields import Require
    from ReplayRetained import SourceKey

    Require(snapshot["baseline"] == baseline and snapshot["status"] in ("held", "returned"),
            "unexpected qualification snapshot")
    declared = verdict["source_pins"]
    cohorts = snapshot["cohorts"]
    Require(isinstance(cohorts, list) and len(cohorts) <= FILE_LIMIT and isinstance(declared, dict)
            and all(IsDigest(pin) for pin in declared.values()), "invalid catalogue evidence roster")
    runs, present, seen, rows = set(), set(), set(), {}
    for entry in reversed(cohorts):
        run = CanonicalPath(Path(entry["run"]))
        name = os.path.normcase(run.name)
        Require(run.is_dir() and name and name not in runs, "redirected or duplicate catalogue run")
        runs.add(name)
        hashes = entry["hashes"]
        Require(isinstance(hashes, dict) and "AuthoringPlan.json" in hashes
                and hashes.keys() <= COHORT_FILES and all(IsDigest(pin) for pin in hashes.values()),
                "invalid catalogue input pins")
        plan = Metadata(evidence.Read(run / "AuthoringPlan.json", expected=hashes["AuthoringPlan.json"],
                                      changed="plan changed"))
        for filename in hashes.keys() - {"AuthoringPlan.json"}:
            evidence.Read(run / filename, expected=hashes[filename])
        path = run / "CatalogueResult.json"
        pin = declared.get(run.name)
        if pin is None:
            Require(entry["status"] != "returned" and Absent(path), "capture results changed")
            evidence.missing.add(path)
            continue
        Require(entry["status"] != "returned" or entry["result_sha256"] == pin, "capture results changed")
        result = Metadata(evidence.Read(path, expected=pin, changed="capture results changed"))
        present.add(run.name)
        Require(result["plan_sha256"] == plan["inputs_sha256"], "result and plan differ")
        for identity, history in sorted(result["samples"].items()):
            sample = plan["samples"][identity]
            if (sample["application"] == "solidworks" and history["status"] in ("read", "decode_unresolved")
                    and history["native_verified"] is True and identity not in seen):
                row = (run, identity, sample, history)
                rows[SourceKey(row)] = row
                seen.add(identity)
    Require(present == declared.keys(), "capture results changed")
    return rows


def ControllerObject(evidence, store, identity, limit=METADATA_LIMIT):
    from FrozenReadiness import IsDigest

    if not IsDigest(identity):
        raise ValueError("invalid controller object identity")
    return evidence.Read(store / "objects" / identity[:2] / identity, limit, identity,
                         changed="controller hash mismatch")


def ConfigureReadOnly(db):
    db.execute("PRAGMA trusted_schema=OFF")
    db.execute("PRAGMA query_only=ON")
    db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, METADATA_LIMIT)
    deadline = monotonic() + 30
    db.set_progress_handler(lambda: monotonic() >= deadline, 2000)


def ControllerResults(evidence, store, jobs):
    from FrozenReadiness import IsDigest, Metadata
    from OperationFields import Require

    ledger = store / "ledger.sqlite3"
    sidecars = [ledger.with_name(ledger.name + suffix) for suffix in ("-wal", "-shm", "-journal")]
    Require(all(Absent(path) for path in sidecars), "controller ledger has SQLite sidecars")
    raw = evidence.Read(ledger, CONTROL_LIMIT)
    Require(raw[:16] == b"SQLite format 3\x00" and raw[18:20] == b"\x01\x01",
            "controller ledger is not standalone rollback-mode SQLite")
    evidence.missing.update(sidecars)
    results = []
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        ConfigureReadOnly(db)
        Require(db.execute(
            "SELECT type FROM pragma_table_list WHERE schema='main' AND name='jobs'"
        ).fetchone() == ("table",), "missing ordinary controller jobs table")
        for job, kind in zip(jobs, ("capture.catalogue.solidworks.batch", "catalogue.decode"), strict=True):
            fields = ("receipt", "result", "fingerprint", "generation")
            Require(isinstance(job["id"], str) and 0 < len(job["id"]) <= 256
                    and all(IsDigest(job[key]) for key in fields[:3])
                    and type(job["generation"]) is int and job["generation"] > 0,
                    "invalid controller job binding")
            rows = db.execute(
                "SELECT receipt, result, fingerprint, generation FROM jobs "
                "WHERE id=? AND state='completed' AND kind=? LIMIT 2", (job["id"], kind),
            ).fetchall()
            Require(rows == [tuple(job[key] for key in fields)], "controller job and report differ")
            receipt = Metadata(ControllerObject(evidence, store, job["receipt"]))
            result = Metadata(ControllerObject(evidence, store, job["result"]))
            Require(receipt["job_id"] == result["receipt"]["job_id"] == job["id"]
                    and receipt["generation"] == job["generation"]
                    and receipt["outcome"] == result["result"]["outcome"] == "completed"
                    and receipt["result_sha256"] == job["result"]
                    and receipt["fingerprint"] == result["result"]["records"]["execution"]["fingerprint"]
                    == job["fingerprint"], "controller receipt mismatch")
            results.append(result)
    return results


def ChildPath(root, relative):
    value = PurePosixPath(relative)
    if (value.is_absolute() or not value.parts or ".." in value.parts
            or "\\" in relative or ":" in relative):
        raise ValueError("invalid checkpoint evidence path")
    return root.joinpath(*value.parts)


def FindCheckpoint(evidence, run, key):
    from FrozenReadiness import Metadata
    from OperationFields import Require
    from Records import digest

    match = None
    for folder in BoundedEntries(run / "NativeCheckpoints"):
        if not (folder.is_dir() or folder.is_symlink() or folder.is_junction()):
            continue
        for path in BoundedEntries(folder):
            if path.suffix.lower() != ".json":
                continue
            checkpoint = Metadata(evidence.Read(path))
            if checkpoint["outcomes"] == {key: None} and checkpoint["exhausted"] is None:
                Require(match is None and path.stem == digest(checkpoint), "checkpoint changed or duplicated")
                match = checkpoint
    Require(match is not None, "missing native checkpoint")
    return match


def ReadCase(row, evidence):
    from CaseEvidence import BindSamples, Observe
    from FrozenReadiness import IsDigest, Metadata
    from OperationFields import Examples, Require
    from ReplayRetained import ReadBundle
    from Records import digest

    run, identity, sample, history = row
    store = run / "Store"
    result, decode = ControllerResults(evidence, store, history["jobs"])
    records = result["result"]["records"]
    proof = records["cases"][identity]
    key = digest(proof["case"])
    Require(records["application"] == "solidworks" and proof["native_verified"] is True
            and proof["verification_mode"] == "fresh_process" and identity == "solidworks:" + key[:16]
            and sample["case"] == dict(proof["case"], id=key[:16]), "wrong native proof")
    role = proof["bundle_artifact"]
    descriptor = result["output_artifacts"][role]
    size = descriptor["size_bytes"]
    Require(type(size) is int and 0 < size <= ARCHIVE_LIMIT
            and proof["archives"] == records["bundles"][role], "native archive roster mismatch")
    bundle = ControllerObject(evidence, store, descriptor["sha256"], size)
    Require(len(bundle) == size, "native bundle size differs")
    sources = ReadBundle(bundle, proof["archives"])
    original = decode["result"]["records"]["samples"]
    decoded = {item["file"]: item["source_sha256"] for item in original}
    Require(len(decoded) == len(original) and decoded == {
        name: descriptor["sha256"] for name, descriptor in proof["archives"].items()
    }, "original decoder inputs differ")

    checkpoint = FindCheckpoint(evidence, run, key)
    names = [name for name in checkpoint["files"] if name.endswith("/measurements.json")]
    Require(len(names) == 1, "missing or ambiguous measured case")
    name = names[0]
    measurement = ChildPath(ChildPath(run, checkpoint["capture"]), name)
    pin = checkpoint["files"][name]
    Require(IsDigest(pin), "invalid measurement SHA-256")
    measured = Metadata(evidence.Read(measurement, expected=pin, changed="measurement digest changed"))
    Require(measured["configured_case"] == proof["case"], "wrong measured case")
    samples = Examples(measured, sources, digest(checkpoint), observer=Observe)
    for entry in samples:
        entry["measurement"] = dict(path=str(measurement.resolve(strict=True)), sha256=pin)
        entry["bundle"] = dict(sha256=descriptor["sha256"], member=entry["file"])
    return BindSamples(row, samples)


def CheckCases(db, record, baseline, slot, evidence, rows, pins, *, qualified):
    from CaseEvidence import CaseToken
    from FrozenReadiness import IsDigest
    from OperationFields import Require
    from QualifiedRead import CheckOwners
    from Records import digest
    from ReplayRetained import SourceKey

    item = record["registry"]["rules"][slot]
    Require(isinstance(evidence, list) and (not qualified or len(evidence) >= 2),
            "incomplete independent qualification")
    used = set()
    for entry in evidence:
        source = entry["source"]
        Require(isinstance(source, list) and len(source) == 3 and isinstance(source[0], str)
                and re.fullmatch(r"solidworks:[0-9a-f]{16}", source[0])
                and all(IsDigest(key) for key in source[1:]), "invalid qualification source identity")
        row = rows.get(tuple(source))
        Require(row is not None and row[2]["case"]["recipe"] == slot.removeprefix("switch/"),
                "missing or different retained qualification case")
        owner = digest(dict(baseline=baseline, slot=slot, source=list(SourceKey(row))))
        marker = db.execute("SELECT reason FROM refused WHERE baseline=? AND slot=?",
                            (baseline, "@projection/" + owner)).fetchone()
        Require(marker == ("complete",), "incomplete projection history")
        case = ReadCase(row, pins)
        Require(used.isdisjoint(case["tokens"]), "duplicate validation evidence")
        used.update(case["tokens"])
        CheckOwners(db, item["worker"], [(owner, case["tokens"])])
        Require(entry["case"] == CaseToken(case["case"]) and len(entry["files"]) == len(case["samples"]),
                "changed qualification case evidence")
        for saved, sample in zip(entry["files"], case["samples"], strict=True):
            Require(all(saved[key] == sample[key] for key in
                        ("source", "checkpoint", "build", "measurement", "bundle"))
                    and saved["native"] == digest(sample["native"])
                    and sorted(saved["fields"]) == record["fields"][slot],
                    "changed qualification save evidence")


def CheckCachedReport(db, baseline, output, workspace):
    from FrozenReadiness import Metadata
    from OperationFields import Require
    from VerifyRules import CheckFrozen, OBSERVATION_VERSION, ReportMarker

    pins = EvidencePins()
    result = output / "Validation.json"
    snapshot = output / "Snapshot.json"
    raw = pins.Read(result)
    verdict = Metadata(raw)
    Require(verdict["baseline"] == baseline, "different qualification baseline")
    marker = db.execute("SELECT reason FROM refused WHERE baseline=? AND slot=?",
                        (baseline, ReportMarker(verdict))).fetchone()
    Require(marker == ("complete",), "unsealed validation report")
    Require(type(verdict.get("observation_version")) is int
            and verdict["observation_version"] == OBSERVATION_VERSION,
            "cached validation lacks verified observations")
    Require(Path(verdict["snapshot"]) == snapshot, "different qualification evidence")
    saved = pins.Read(snapshot)
    Require(verdict["snapshot_sha256"] == sha256(saved).hexdigest(), "different qualification evidence")

    record = CheckFrozenInputs(db, baseline, pins)
    rules = record["registry"]["rules"]
    Require(verdict["reader_revision"] == record["reader_revision"], "different qualification reader revision")
    qualified, held = verdict["qualified"], verdict["held"]
    Require(isinstance(qualified, dict) and isinstance(held, dict)
            and not qualified.keys() & held.keys() and (qualified.keys() | held.keys()) == rules.keys()
            and verdict["status"] == ("held" if held else "qualified"), "invalid qualification roster")

    snapshot_info = Metadata(saved)
    rows = CandidateRows(snapshot_info, verdict, baseline, pins)
    if qualified or any(proof.get("compared") for proof in held.values()):
        CopyPinnedSources(Path(record["reader"]), record["reader_revision"], "src", workspace / "Reader")
        sys.path.append(str(workspace / "Reader" / "src"))
    for slot, proof in qualified.items():
        item = rules[slot]
        refused = db.execute("SELECT 1 FROM refused WHERE baseline=? AND slot=?", (baseline, slot)).fetchone()
        Require(not refused and item["worker"] not in record["held"], "validation slot is not qualified")
        Require(proof == dict(item, evidence=proof["evidence"]), "changed qualification rule")
        CheckCases(db, record, baseline, slot, proof["evidence"], rows, pins, qualified=True)
    for slot, proof in held.items():
        CheckCases(db, record, baseline, slot, proof.get("compared", []), rows, pins, qualified=False)

    CheckFrozen(record)
    pins.Recheck()
    passed, blocked = sorted(qualified), sorted(held)
    roster = record.get("training_custody_roster")
    locations = None
    absences = set(pins.missing)
    if roster is not None:
        locations = {key: value for key, value in roster.items() if key != "files"}
        for name in roster["files"]:
            if Path(name).name.casefold() == "ledger.sqlite3":
                absences.update(Path(name + suffix) for suffix in ("-wal", "-shm", "-journal"))
    return dict(
        state="held" if blocked else "research",
        summary=f"validation reports {len(passed)} qualified rules, {len(blocked)} held",
        qualified=passed, held=blocked, detail=str(result), validation_sha256=sha256(raw).hexdigest(),
        frozen_pins=pins.files, expected_absences=sorted(map(str, absences)),
        training_custody_locations=locations,
    )


def _CheckCached(selector, revision, store, baseline, output):
    CheckSelector(selector, revision)
    with TemporaryDirectory(prefix="kit-cached-") as directory:
        workspace = Path(directory).resolve()
        CopyPinnedSources(selector, revision, "re/automation", workspace / "Selector")
        automation = workspace / "Selector" / "re" / "automation"
        authoring = automation / "InferenceGrid" / "Authoring"
        sys.path[:0] = [str(authoring / "Independent"), str(authoring), str(automation)]
        state = ReadStore(store, baseline, output, workspace)
    CheckSelector(selector, revision)
    return state


def ReadStore(store, baseline, output, workspace):
    from ExposureSchema import CheckSchema
    from FrozenReadiness import IsDigest
    from OperationFields import Require

    Require(IsDigest(baseline), "invalid qualification baseline")
    Require(store.name == "Exposure.sqlite3", "wrong exposure store")
    before = FileVersion(store, ARCHIVE_LIMIT)
    sidecars = [store.with_name(store.name + suffix) for suffix in ("-wal", "-shm", "-journal")]
    for path in sidecars:
        if not Absent(path):
            FileVersion(path, ARCHIVE_LIMIT)
    Require(output.is_absolute() and output.resolve(strict=True) == output and output.is_dir(),
            "redirected qualification evidence directory")
    with closing(sqlite3.connect(store.as_uri() + "?mode=ro", uri=True, isolation_level=None, timeout=2)) as db:
        ConfigureReadOnly(db)
        version = db.execute("PRAGMA data_version").fetchone()
        db.execute("BEGIN")
        CheckSchema(db)
        state = CheckCachedReport(db, baseline, output, workspace)
        db.execute("COMMIT")
        Require(db.execute("PRAGMA data_version").fetchone() == version, "exposure store changed during read")
        Require(FileVersion(store, ARCHIVE_LIMIT) == before, "exposure store changed during read")
        for path in sidecars:
            if not Absent(path):
                FileVersion(path, ARCHIVE_LIMIT)
    return state


def ReadCachedQualification(policy, output):
    command = [
        sys.executable, "-I", "-S", "-B", "-X", "utf8", Path(__file__).resolve(),
        "--selector", policy["selector"], "--revision", policy["selector_revision"],
        "--store", policy["store"], "--baseline", policy["baseline"], "--output", output,
    ]
    try:
        result = subprocess.run(command, capture_output=True, encoding="utf-8", timeout=120)
    except subprocess.SubprocessError as error:
        raise ValueError("cached qualification check timed out") from error
    if result.returncode:
        raise ValueError(result.stderr.strip().splitlines()[-1] if result.stderr.strip()
                         else "cached qualification check failed")
    return json.loads(result.stdout)


def Main():
    parser = ArgumentParser(allow_abbrev=False)
    parser.add_argument("--selector", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--store", required=True, type=Path)
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--include-frozen-pins", action="store_true")
    args = parser.parse_args()
    for name in tuple(os.environ):
        if name.upper().startswith("GIT_"):
            del os.environ[name]
    os.environ.update(GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    try:
        state = _CheckCached(args.selector, args.revision, args.store, args.baseline, args.output)
    except (BadZipFile, ImportError, KeyError, IndexError, OSError, RuntimeError, TypeError, ValueError,
            sqlite3.Error, subprocess.SubprocessError) as error:
        parser.exit(1, f"cached qualification: {error}\n")
    if not args.include_frozen_pins:
        state.pop("frozen_pins")
        state.pop("expected_absences")
        state.pop("training_custody_locations")
    payload = json.dumps(state, allow_nan=False, ensure_ascii=False)
    if len(payload.encode("utf-8")) + 1 > REPLY_LIMIT:
        parser.exit(1, "cached qualification: result exceeded its byte limit\n")
    print(payload)


if __name__ == "__main__":
    Main()
