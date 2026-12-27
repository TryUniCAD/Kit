# SPDX-License-Identifier: MIT
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import OwnerReadinessReceipt as helper


def digest(data):
    return sha256(data).hexdigest()


def file_digest(path):
    return digest(path.read_bytes())


def write_json(path, value):
    path.write_bytes((json.dumps(value, sort_keys=True, indent=2) + "\n").encode())
    return path


def run(script, arguments, root, env=None):
    return subprocess.run(
        [sys.executable, "-E", "-s", "-S", "-B", str(script), *map(str, arguments)],
        cwd=root, env=env, capture_output=True, timeout=100, check=False,
    )


def fixture(root):
    cohort = "/synthetic-only/absent/Inputs"
    names = ("Supervisor.json", "Reader.txt", "Registry.json")
    pins = {
        f"{cohort}/{names[i] if i < 3 else f'pin-{i:03}.txt'}":
            digest(f"synthetic local fixture {i:03}\n".encode())
        for i in range(618)
    }
    supervisor, reader, registry = list(pins)[:3]
    rules = {
        "synthetic-slot": {"worker": "synthetic-worker", "rule": digest(b"synthetic-rule")},
        "second-slot": {"worker": "synthetic-worker", "rule": digest(b"synthetic-rule-two")},
    }
    record = {
        "control_exposure_version": 2, "registry": {"rules": rules},
        "fields": {slot: ["synthetic-field"] for slot in rules},
        "pins": {key: value for key, value in pins.items() if key != registry},
        "gate": {key: pins[key] for key in (supervisor, registry)},
        "supervisor": supervisor, "runner": reader, "reader": reader,
        "reader_revision": "synthetic-reader-revision", "manifests": {}, "held": {},
        "exposures": {"synthetic-worker": {"count": 1, "sha256": digest(b'["synthetic-token"]')}},
        "native_acceptance": "not_established",
    }
    baseline = digest(json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
    store = root / "Store"
    store.mkdir()
    backup = store / "Exposure.sqlite3"
    with closing(sqlite3.connect(root / "Seed.sqlite3")) as seed:
        with seed:
            seed.execute("CREATE TABLE exposure (worker TEXT, token TEXT, owner TEXT, PRIMARY KEY(worker, token))")
            seed.execute("CREATE TABLE frozen (identity TEXT PRIMARY KEY, payload TEXT NOT NULL)")
            seed.execute("CREATE TABLE refused (baseline TEXT, slot TEXT, reason TEXT, PRIMARY KEY(baseline, slot))")
            seed.execute("INSERT INTO frozen VALUES (?, ?)", (baseline, json.dumps(record)))
            seed.execute("INSERT INTO exposure VALUES (?, ?, 'training')", ("synthetic-worker", "synthetic-token"))
        with closing(sqlite3.connect(backup)) as db:
            seed.backup(db)
    hashes = {
        name: digest(name.encode()) for name in (
            "AuthoringPlan.json", "AuthoringRun.json", "Supervisor.json",
            "Registry.json", "SolidWorksHost.json", "AuthoringSubmissions.json",
        )
    }
    hashes.update({"Supervisor.json": pins[supervisor], "Registry.json": pins[registry]})
    snapshot = write_json(root / "Snapshot.json", {
        "baseline": baseline, "status": "returned",
        "cohorts": [{"run": cohort, "status": "returned", "completed": 2, "cases": 2,
                     "verified": 2, "hashes": hashes, "result_sha256": digest(b"synthetic-result")}],
    })
    observations = write_json(root / "Observations.json", pins)
    return baseline, backup, snapshot, observations, pins


def exercise(repo, root):
    cli = helper.pinned_cli(repo, root / "ReferenceSource")
    baseline, backup, snapshot, observations, pins = fixture(root)
    cases = {}

    def prepare_report(name, *, source=backup, observed=observations, owner=True, code=0):
        report = root / f"{name}.json"
        args = [source.parent, "--output", report, "readiness", baseline, snapshot,
                "--snapshot-sha256", file_digest(snapshot), "--immutable-copy",
                "--backup-sha256", file_digest(source), "--pin-observations", observed]
        if owner:
            args += ["--owner-mode", "--pin-observations-sha256", file_digest(observed)]
        env = os.environ.copy()
        env.update(dict.fromkeys(("TMP", "TEMP", "TMPDIR"), str(root)))
        result = run(cli, args, root, env)
        if result.returncode != code or result.stderr:
            raise RuntimeError((name, result.returncode, result.stdout, result.stderr))
        return report

    readiness = prepare_report("Readiness")
    value = json.loads(readiness.read_bytes())
    assert value["pin_observation_coverage"]["matching_paths"] == 618
    partial = write_json(root / "Partial.json", dict(list(pins.items())[:-1]))
    partial_report = prepare_report("PartialReadiness", observed=partial, code=3)
    assert json.loads(partial_report.read_bytes())["pin_observation_coverage"]["missing_paths"] == 1
    extra = write_json(root / "Extra.json", {**pins, "/synthetic-only/absent/extra": digest(b"extra")})
    extra_report = prepare_report("ExtraReadiness", observed=extra, code=3)
    assert json.loads(extra_report.read_bytes())["pin_observation_coverage"]["unexpected_paths"] == 1
    metadata = prepare_report("MetadataReadiness", owner=False)
    refused_backup = root / "RefusedStore" / backup.name
    refused_backup.parent.mkdir()
    shutil.copyfile(backup, refused_backup)
    with closing(sqlite3.connect(refused_backup)) as db, db:
        db.execute("INSERT INTO refused VALUES (?, ?, ?)", (baseline, "synthetic-slot", "synthetic refusal"))
    refused_report = prepare_report("RefusedReadiness", source=refused_backup)
    assert json.loads(refused_report.read_bytes())["held_slots"] == {"synthetic-slot": "persisted_slot_refusal"}

    altered = write_json(root / "AlteredReadiness.json", {**value, "deferred": []})
    forged = write_json(root / "ErasedHold.json", {
        **json.loads(refused_report.read_bytes()), "held_slots": {},
    })
    fake_pass_partial = write_json(root / "FalseFullCoverage.json", {
        **value, "expected_pin_observations_sha256": file_digest(partial),
        "pin_observations_sha256": file_digest(partial),
    })
    input_files = (snapshot, backup, observations, readiness, partial, extra, partial_report, extra_report,
                   metadata, refused_backup, refused_report, altered, forged, fake_pass_partial)
    before = {path: file_digest(path) for path in input_files}

    def command(output, *, source=backup, observed=observations, original=readiness):
        return {
            "kit-repo": repo, "baseline-sha256": baseline, "snapshot": snapshot,
            "snapshot-sha256": before[snapshot], "backup": source, "backup-sha256": before[source],
            "observations": observed, "observations-sha256": before[observed], "readiness": original,
            "readiness-sha256": before[original], "output": output,
        }

    def invoke(options):
        args = [item for name, value in options.items() for item in (f"--{name}", value)]
        return run(Path(helper.__file__).resolve(), args, root)

    def rejected(name, diagnostic, *, code=1, drop=None, override=None, **inputs):
        output = root / f"{name}.json"
        options = command(output, **inputs)
        if override is not None:
            options.update(override)
        if drop is not None:
            del options[drop]
        result = invoke(options)
        assert result.returncode == code and diagnostic.encode() in result.stderr, (name, result)
        assert not output.exists(), name
        cases[name] = code

    output = root / "Receipt.json"
    ok = invoke(command(output))
    assert ok.returncode == 0 and not ok.stderr, ok
    expected = {
        "schema": "kit-owner-readiness-receipt/v1", "kit_revision": helper.KIT_REVISION,
        "baseline_sha256": baseline, "snapshot_sha256": before[snapshot],
        "backup_sha256": before[backup], "observations_sha256": before[observations],
        "readiness_sha256": before[readiness], "eligibility": "not_established",
        "authorization": "not_established", "native_acceptance": "not_established",
    }
    assert json.loads(output.read_bytes()) == expected
    cases["full_618_pin_replay"] = 0

    for name in ("baseline", "snapshot", "backup", "observations", "readiness"):
        flag = f"{name}-sha256"
        rejected(f"missing_{name}_pin", f"--{flag}", code=2, drop=flag)
        rejected(f"wrong_{name}_pin", "does not bind" if name == "baseline" else "SHA-256 differs",
                 override={flag: "0" * 64})
    rejected("legacy_mode", "must be an owner-mode object", original=metadata)
    rejected("partial_coverage", "has outstanding issues", observed=partial, original=partial_report)
    rejected("excess_observations", "has outstanding issues", observed=extra, original=extra_report)
    rejected("held_slot_with_metadata_checked", "has held slots", source=refused_backup, original=refused_report)
    rejected("edited_replay", "recomputed readiness bytes differ", original=altered)
    rejected("erased_hold", "recomputed readiness bytes differ", source=refused_backup, original=forged)
    rejected("claims_full_coverage_but_replay_held", "recomputed owner-mode readiness is held",
             observed=partial, original=fake_pass_partial)
    for suffix in ("-wal", "-shm", "-journal"):
        reserved = backup.with_name(backup.name + suffix)
        assert invoke(command(reserved)).returncode == 1 and not reserved.exists()
        cases["reserved" + suffix] = 1
    duplicate = root / "Duplicate.json"
    args = [item for key, value in command(duplicate).items() for item in (f"--{key}", value)]
    repeated = run(Path(helper.__file__).resolve(), args + ["--baseline-sha256=" + baseline], root)
    assert repeated.returncode == 2 and b"repeated option" in repeated.stderr and not duplicate.exists()
    cases["duplicate_option"] = 2

    sidecar = backup.with_name(backup.name + "-wal")
    sidecar.write_bytes(b"synthetic companion marker")
    try:
        rejected("backup_sidecar", "without SQLite sidecars")
    finally:
        sidecar.unlink()
    hardlink = root / "ReadinessHardLink.json"
    hardlink.hardlink_to(readiness)
    try:
        rejected("linked_input", "without links", override={"readiness": hardlink})
    finally:
        hardlink.unlink()

    original_bytes = output.read_bytes()
    collision = invoke(command(output))
    assert collision.returncode == 1 and output.read_bytes() == original_bytes
    cases["existing_receipt_preserved"] = 1

    parallel_output = root / "ParallelReceipt.json"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(invoke, (command(parallel_output), command(parallel_output))))
    assert sorted(result.returncode for result in results) == [0, 1], results
    assert parallel_output.read_bytes() == original_bytes
    cases["competing_publications"] = [0, 1]

    assert {path: file_digest(path) for path in input_files} == before
    assert list(backup.parent.iterdir()) == [backup]
    assert list(refused_backup.parent.iterdir()) == [refused_backup]
    return {"revision": helper.KIT_REVISION, "unchanged_inputs": len(before), "process_cases": cases}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run the process checks without Python optimization")
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit-repo", required=True, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="checks-") as directory:
        print(json.dumps(exercise(args.kit_repo.resolve(), Path(directory).resolve()), indent=2))
