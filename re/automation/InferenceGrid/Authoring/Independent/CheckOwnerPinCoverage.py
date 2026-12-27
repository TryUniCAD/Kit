# SPDX-License-Identifier: MIT
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


CLI = Path(__file__).with_name("IndependentRules.py")
HASH_NAMES = (
    "AuthoringPlan.json", "AuthoringRun.json", "Supervisor.json",
    "Registry.json", "SolidWorksHost.json", "AuthoringSubmissions.json",
)


def digest(data):
    return sha256(data).hexdigest()


def file_digest(path):
    return digest(path.read_bytes())


def json_file(path, content):
    path.write_bytes((json.dumps(content, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    return path


def metadata_digest(content):
    return digest(json.dumps(content, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))


def create_store(directory, baseline, record):
    directory.mkdir()
    with closing(sqlite3.connect(directory / "Exposure.sqlite3")) as db, db:
        assert db.execute("PRAGMA journal_mode=DELETE").fetchone() == ("delete",)
        db.execute("CREATE TABLE exposure (worker TEXT, token TEXT, owner TEXT, PRIMARY KEY(worker, token))")
        db.execute("CREATE TABLE frozen (identity TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("CREATE TABLE refused (baseline TEXT, slot TEXT, reason TEXT, PRIMARY KEY(baseline, slot))")
        if record is not None:
            db.execute("INSERT INTO frozen VALUES (?, ?)", (baseline, json.dumps(record)))
            db.execute("INSERT INTO exposure VALUES (?, ?, 'training')", ("synthetic-worker", "synthetic-token"))


def exercise(run):
    reports = run / "Reports"
    reports.mkdir()
    catalogue = run / "SyntheticCatalogue"
    catalogue.mkdir()
    pin_inputs = {
        catalogue / "Supervisor.json": b'{"fixture": "supervisor"}\n',
        run / "SyntheticReader.txt": b"synthetic reader metadata\n",
        catalogue / "Registry.json": b'{"fixture": "registry"}\n',
    }
    for path, data in pin_inputs.items():
        path.write_bytes(data)
    supervisor, reader, registry = pin_inputs
    pins = {str(path): digest(data) for path, data in pin_inputs.items() if path != registry}
    gate = {str(path): digest(pin_inputs[path]) for path in (supervisor, registry)}
    record = {
        "control_exposure_version": 2,
        "registry": {"rules": {"synthetic-slot": {"worker": "synthetic-worker", "rule": digest(b"synthetic-rule")}}},
        "fields": {"synthetic-slot": ["synthetic-field"]},
        "pins": pins, "gate": gate, "supervisor": str(supervisor), "runner": str(reader), "reader": str(reader),
        "reader_revision": "synthetic-reader-revision", "manifests": {}, "held": {},
        "exposures": {
            "synthetic-worker": {"count": 1, "sha256": digest(b'["synthetic-token"]')},
        },
        "native_acceptance": "not_established",
    }
    baseline = metadata_digest(record)
    store = run / "Store"
    absent_baseline_store = run / "EmptyStore"
    create_store(store, baseline, record)
    create_store(absent_baseline_store, baseline, None)

    cohort_hashes = {name: digest(name.encode("utf-8")) for name in HASH_NAMES}
    cohort_hashes.update({path.name: gate[str(path)] for path in (supervisor, registry)})
    snapshot = json_file(run / "Snapshot.json", {
        "baseline": baseline, "status": "returned",
        "cohorts": [{"run": str(catalogue), "status": "returned", "completed": 2, "cases": 2, "verified": 2,
                     "hashes": cohort_hashes, "result_sha256": digest(b"synthetic-result")}],
    })
    observed = {str(path): file_digest(path) for path in pin_inputs}
    if sys.platform == "win32":
        observed[str(registry).replace("\\", "/").swapcase()] = observed.pop(str(registry))
    complete = json_file(run / "Complete.json", observed)
    complete_digest = file_digest(complete)
    partial = json_file(run / "Partial.json", {str(supervisor): observed[str(supervisor)]})
    excess = json_file(run / "Excess.json", {**observed, str(run / "Extra.txt"): digest(b"synthetic-extra")})
    altered = run / "AlteredBytes.json"
    altered.write_bytes(complete.read_bytes() + b"\n")
    wrong_value = json_file(run / "WrongValue.json", {**observed, str(supervisor): digest(b"changed value")})
    empty = json_file(run / "Empty.json", {})
    duplicate = run / "DuplicateKey.json"
    key = json.dumps(str(supervisor))
    value = json.dumps(observed[str(supervisor)])
    duplicate.write_bytes(f"{{{key}: {value}, {key}: {value}}}\n".encode("utf-8"))
    if sys.platform == "win32":
        alias = str(supervisor).replace("\\", "/").swapcase()
    else:
        alias = supervisor.parent.as_posix() + "/./" + supervisor.name
    duplicate_path = json_file(run / "DuplicatePath.json", {**observed, alias: observed[str(supervisor)]})
    inputs = {path: file_digest(path) for path in run.rglob("*") if path.is_file()}

    def invoke(name, flags, source):
        report_path = reports / f"{name}.json"
        command = [
            sys.executable, "-E", "-s", "-B", str(CLI), str(source), "--output", str(report_path),
            "readiness", baseline, str(snapshot), "--snapshot-sha256", inputs[snapshot], "--immutable-copy",
            *flags,
        ]
        result = subprocess.run(command, cwd=run, capture_output=True, text=True, timeout=30)
        assert not result.stderr, (name, result.returncode, result.stdout, result.stderr)
        assert report_path.is_file(), (name, result.returncode, result.stdout)
        report = json.loads(report_path.read_bytes())
        assert json.loads(result.stdout) == {"status": report["status"], "baseline": baseline}, name
        assert report["baseline"] == baseline, name
        for field in ("eligibility", "authorization", "native_acceptance"):
            assert report[field] == "not_established", (name, field, report)
        return result.returncode, report

    def coverage(seen=None, covered=0, matched=0, missing=3, extra=None, verified=None, frozen=3):
        return {
            "frozen_paths": frozen, "observed_paths": seen, "covered_paths": covered,
            "matching_paths": matched, "missing_paths": missing, "unexpected_paths": extra,
            "digest_matches": verified,
        }

    cases = []

    def check(name, expected, *, owner=True, file=None, pin=None, code=3, issue=None, reason=None,
              source=store):
        flags = ["--owner-mode"] if owner else []
        if file is not None:
            flags += ["--pin-observations", str(file)]
        if pin is not None:
            flags += ["--pin-observations-sha256", pin]
        actual_code, report = invoke(name, flags, source)
        assert actual_code == code, (name, actual_code, report)
        assert report["mode"] == ("owner" if owner else "metadata"), (name, report)
        assert report["status"] == ("metadata_checked" if code == 0 else "held"), (name, report)
        assert report["pin_observation_coverage"] == expected, (name, report)
        assert report["pin_comparisons"]["snapshot_metadata"] == (2 if source == store else 0), (name, report)
        assert report["declared_verified_cases"] == 2, (name, report)
        compared = expected["covered_paths"]
        assert report["pin_comparisons"].get("supplied_observations", 0) == compared, (name, report)
        assert report["training_inventory"] == (
            "matches_frozen_baseline" if source == store else "not_established"
        ), (name, report)
        if code == 0:
            assert report["issues"] == [], (name, report)
        else:
            assert any(row["check"] == issue and (reason is None or reason in row.get("reason", ""))
                       for row in report["issues"]), (name, report)
        if owner or pin is not None:
            assert report["expected_pin_observations_sha256"] == pin, (name, report)
        if expected["digest_matches"] is not None:
            assert report["pin_observations_sha256"] == inputs[file], (name, report)
        cases.append({
            "case": name, "exit": code, "status": report["status"], "coverage": expected,
            "snapshot_comparisons": report["pin_comparisons"]["snapshot_metadata"],
            "observation_comparisons": report["pin_comparisons"].get("supplied_observations", 0),
            "issues": report["issues"],
        })

    check("OwnerMissingArgument", coverage(), pin=complete_digest,
          issue="pin_observations", reason="requires --pin-observations")
    check("OwnerMissingFile", coverage(), file=run / "Absent.json", pin=complete_digest,
          issue="pin_observations", reason="Absent.json")
    check("OwnerMissingDigest", coverage(), file=complete,
          issue="pin_observations", reason="requires a separate lowercase")
    check("OwnerInvalidDigest", coverage(), file=complete, pin="A" * 64,
          issue="pin_observations", reason="requires a separate lowercase")
    check("OwnerPartial", coverage(seen=1, covered=1, matched=1, missing=2, extra=0, verified=True),
          file=partial, pin=inputs[partial], issue="pin_observations", reason="cover every frozen pin path")
    check("OwnerExcess", coverage(seen=4, covered=3, matched=3, missing=0, extra=1, verified=True),
          file=excess, pin=inputs[excess], issue="pin_observations", reason="outside the frozen pin map")
    check("OwnerAlteredBytes", coverage(verified=False), file=altered, pin=complete_digest,
          issue="pin_observations", reason="SHA-256 differs")
    check("OwnerWrongValue", coverage(seen=3, covered=3, matched=2, missing=0, extra=0, verified=True),
          file=wrong_value, pin=inputs[wrong_value], issue="pin_change")
    check("OwnerEmpty", coverage(seen=0, extra=0, verified=True), file=empty, pin=inputs[empty],
          issue="pin_observations", reason="are empty")
    check("OwnerDuplicateKey", coverage(verified=True), file=duplicate, pin=inputs[duplicate],
          issue="pin_observations", reason="duplicate JSON key")
    check("OwnerDuplicatePath", coverage(verified=True), file=duplicate_path, pin=inputs[duplicate_path],
          issue="pin_observations", reason="duplicate path")
    check("OwnerUnavailableFrozenMap", coverage(seen=3, frozen=None, missing=None, verified=True),
          source=absent_baseline_store, file=complete, pin=complete_digest,
          issue="pin_observations", reason="frozen pin map unavailable")
    check("OwnerSuccess", coverage(seen=3, covered=3, matched=3, missing=0, extra=0, verified=True),
          file=complete, pin=complete_digest, code=0)
    check("LegacyAbsent", coverage(), owner=False, code=0)
    check("LegacyPartial", coverage(seen=1, covered=1, matched=1, missing=2, extra=0),
          owner=False, file=partial, code=0)
    check("LegacyComplete", coverage(seen=3, covered=3, matched=3, missing=0, extra=0),
          owner=False, file=complete, code=0)
    check("LegacyExcess", coverage(seen=4, covered=3, matched=3, missing=0, extra=1), owner=False, file=excess,
          issue="pin_observations", reason="outside the frozen pin map")
    check("DigestWithoutOwnerMode", coverage(), owner=False, file=complete, pin=complete_digest,
          issue="pin_observations", reason="requires --owner-mode")
    for path, identity in inputs.items():
        assert file_digest(path) == identity, path
    for directory in (store, absent_baseline_store):
        assert sorted(path.name for path in directory.iterdir()) == ["Exposure.sqlite3"], directory
    print(f"{len(cases)} synthetic process cases passed and {len(inputs)} inputs remained unchanged")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run the exercise without Python optimization")
    with tempfile.TemporaryDirectory(prefix="OwnerPinCoverage-") as directory:
        exercise(Path(directory))
