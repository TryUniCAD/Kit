# SPDX-License-Identifier: MIT

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

BASE = "89004a5ffb4967cf087496e4ce83b5e60a2466e7"
INSPECTOR = "5f23e121926e6915d2e0801024ef7b7d2a641dc5"
TOOLS = Path("re/automation/InferenceGrid/Authoring/Independent")
CLI = "GapPairedRecovery.py"
HERE = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    return digest(path.read_bytes())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def put(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    return file_digest(path)


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def extract(repo, tree, commit, names):
    directory = tree / TOOLS
    directory.mkdir(parents=True, exist_ok=True)
    for name in names:
        path = (TOOLS / name).as_posix()
        data = subprocess.run(
            ["git", "show", f"{commit}:{path}"], cwd=repo, check=True, capture_output=True,
        ).stdout
        (directory / name).write_bytes(data)
    return directory


def config_fixture(run):
    installation = run / "synthetic-installation"
    guard = installation / "Guard"
    guard.mkdir(parents=True)
    (installation / "Output").mkdir()
    (installation / "Store").mkdir()
    supervisor = guard / "SupervisorConfig.json"
    worker = guard / "Worker.json"
    gap = guard / "Gap.json"
    repair = guard / "Repair.json"
    registry = guard / "Registry.json"
    revision = "a" * 40
    reader = "b" * 40
    registry_pin = put(registry, {"reader_revision": reader})
    worker_pin = put(worker, {"synthetic": True})
    gap_pin = put(gap, {
        "store": str(installation / "Store"),
        "stop_marker": str(guard / "Stop.json"),
        "intake": {"revision": revision, "reader": {"revision": reader}},
    })
    repair_pin = put(repair, {
        "gap_config": str(gap), "registry_config": str(registry), "registry_sha256": registry_pin,
    })
    put(supervisor, {
        "revision": revision, "snapshot": "c" * 64, "output": str(installation / "Output"),
        "workers": {"synthetic": {"config": worker.name, "revision": revision, "config_sha256": worker_pin}},
        "gap_progress": {"config": str(gap), "sha256": gap_pin},
        "gap_repairs": {"config": str(repair), "sha256": repair_pin},
    })
    manifest = run / "manifest.json"
    files = [supervisor, worker, gap, repair, registry]
    manifest_pin = put(manifest, {
        "supervisor": str(supervisor),
        "files": [
            {"original": str(path), "backup": path.name, "sha256": file_digest(path)} for path in files
        ],
    })
    return installation, manifest, manifest_pin, files


def exposure_fixture(run):
    baseline = run / "baseline.json"
    record = {
        "registry": {"rules": {"r": {"worker": "worker"}}}, "held": {},
        "exposures": {"worker": {"count": 1, "sha256": digest(b'["train-a"]')}},
    }
    put(baseline, record)
    baseline_pin = digest(canonical(record))
    inventory = {
        "exposure": [["worker", "train-a", "training"]],
        "frozen": [[baseline_pin, json.dumps(record)]],
        "refused": [[baseline_pin, "synthetic-slot", "pending"]],
    }
    source = run / "source.sqlite"
    with sqlite3.connect(source) as db:
        db.executescript(
            "CREATE TABLE exposure (worker TEXT, token TEXT, owner TEXT, PRIMARY KEY(worker, token));"
            "CREATE TABLE frozen (identity TEXT PRIMARY KEY, payload TEXT NOT NULL);"
            "CREATE TABLE refused (baseline TEXT, slot TEXT, reason TEXT, PRIMARY KEY(baseline, slot));"
        )
        db.executemany("INSERT INTO exposure VALUES (?,?,?)", inventory["exposure"])
        db.executemany("INSERT INTO frozen VALUES (?,?)", inventory["frozen"])
        db.executemany("INSERT INTO refused VALUES (?,?,?)", inventory["refused"])
    db.close()
    return source, baseline, baseline_pin, inventory


def exercise(repo, run):
    config_tools = HERE
    exposure_tools = extract(repo, run / "inspector", INSPECTOR, [
        "InspectExposureBackup.py", "BackupExposure.py", "ExposureSchema.py", "TrainingInventory.py",
    ])
    inspector = exposure_tools / "InspectExposureBackup.py"
    inspector_pin = file_digest(inspector)
    calls = []

    def call(case, script, flags, expected=0, python_flags="-IB"):
        proc = subprocess.run(
            [sys.executable, python_flags, str(script), *map(str, flags)],
            cwd=run, capture_output=True, text=True, timeout=30,
        )
        calls.append({
            "case": case, "exit": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr,
        })
        require(proc.returncode == expected, f"{case}: exit {proc.returncode}: {proc.stdout} {proc.stderr}")
        return json.loads(proc.stdout)

    installation, manifest, manifest_pin, originals = config_fixture(run)
    config_backup = run / "config-backup"
    call("create config backup", config_tools / "GapRecoveryBackup.py", [
        "--manifest", manifest, "--manifest-sha256", manifest_pin,
        "--live-root", installation, "--destination", config_backup,
    ])
    source, baseline, baseline_pin, inventory = exposure_fixture(run)

    def backup_exposure(name, store_pin):
        path = run / name
        receipt = call(f"create {name}", exposure_tools / "BackupExposure.py", [
            "--source", source, "--output", path, "--baseline", baseline,
            "--baseline-sha256", baseline_pin, "--store-sha256", store_pin,
        ])
        return path, receipt["sha256"]

    store_pin = digest(canonical(inventory))
    exposure, exposure_pin = backup_exposure("exposure.sqlite", store_pin)
    checkpoint = run / "retained" / "Checkpoint.json"
    checkpoint.parent.mkdir()
    fields = {
        "manifest_sha256": manifest_pin, "file_sha256": exposure_pin,
        "baseline_sha256": baseline_pin, "store_sha256": store_pin,
    }
    checkpoint_pin = put(checkpoint, fields)

    unrelated_row = [baseline_pin, "other-slot", "pending"]
    with sqlite3.connect(source) as connection:
        connection.execute("INSERT INTO refused VALUES (?,?,?)", unrelated_row)
    connection.close()
    inventory["refused"] = sorted([*inventory["refused"], unrelated_row])
    unrelated_store = digest(canonical(inventory))
    unrelated, unrelated_pin = backup_exposure("unrelated.sqlite", unrelated_store)
    independent = call("inspect unrelated backup with its own pins", inspector, [
        "--backup", unrelated, "--file-sha256", unrelated_pin, "--baseline", baseline,
        "--baseline-sha256", baseline_pin, "--store-sha256", unrelated_store,
    ])
    require(independent["sha256"] == unrelated_pin, "unrelated backup did not independently verify")

    shared = {
        "checkpoint": checkpoint, "checkpoint-sha256": checkpoint_pin,
        "config-backup": config_backup, "exposure-backup": exposure, "baseline": baseline,
        "inspector": inspector, "inspector-sha256": inspector_pin, "installation-root": installation,
    }

    def invoke(case, target, expected=0, **changes):
        options = shared | {"destination": target} | changes
        flags = [item for key, value in options.items() for item in (f"--{key}", value)]
        return call(case, config_tools / CLI, flags, expected)

    retained = [checkpoint, baseline, exposure, unrelated, *config_backup.iterdir(), *originals]
    retained_pins = {path: file_digest(path) for path in retained}

    staged = run / "paired-stage"
    receipt = invoke("stage retained pair", staged)
    require(receipt == json.loads((staged / "Pairing.json").read_bytes()), "pair receipt differs")
    require(receipt["status"] == "paired_staging_verified", "pair status differs")
    require(receipt["checkpoint_sha256"] == checkpoint_pin, "checkpoint pin differs")
    require(receipt["inspector_sha256"] == inspector_pin, "inspector pin differs")
    config = json.loads((staged / "Inventory.json").read_bytes())
    require(config == receipt["configuration"], "configuration inventory differs")
    require(config["status"] == "config_only_verified", "configuration status differs")
    require({Path(row["original"]) for row in config["files"]} == set(originals), "configuration roster differs")
    for row in config["files"]:
        require(file_digest(staged / row["restored"]) == retained_pins[Path(row["original"])] == row["sha256"],
                "staged configuration bytes differ")
    require(file_digest(staged / "exposure.sqlite") == exposure_pin, "staged exposure bytes differ")
    require(all(receipt["exposure"][field] == "not_assessed" for field in ("eligibility", "freshness", "recovery")),
            "exposure receipt overclaims")

    incomplete = run / "incomplete-config"
    shutil.copytree(config_backup, incomplete)
    (incomplete / "Worker.json").unlink()
    wrong_baseline = run / "wrong-baseline.json"
    put(wrong_baseline, {})
    wrong_store_checkpoint = run / "wrong-store-checkpoint.json"
    wrong_store_pin = put(wrong_store_checkpoint, fields | {"store_sha256": unrelated_store})
    wrong_manifest = run / "wrong-config-manifest"
    shutil.copytree(config_backup, wrong_manifest)
    alternative_manifest = wrong_manifest / "Manifest.json"
    alternative_manifest.write_bytes(manifest.read_bytes() + b"\n")
    independent_config = call("rehearse alternative manifest with its own pin",
                              config_tools / "GapRecoveryRehearsal.py", [
        "--manifest", alternative_manifest, "--manifest-sha256", file_digest(alternative_manifest),
        "--live-root", installation, "--destination", run / "alternative-config-rehearsal",
    ])
    require(independent_config["status"] == "config_only_verified",
            "alternative manifest did not independently verify")
    duplicate_checkpoint = run / "duplicate-checkpoint.json"
    duplicate_checkpoint.write_text(
        json.dumps(fields)[:-1] + f', "file_sha256": "{exposure_pin}"}}', encoding="utf-8",
    )

    rejected = run / "must-stay-absent"
    for case, reason, changes in [
        ("missing configuration snapshot", "missing-config", {"config-backup": run / "missing-config"}),
        ("missing exposure snapshot", "missing.sqlite", {"exposure-backup": run / "missing.sqlite"}),
        ("incomplete config backup", "Worker.json", {"config-backup": incomplete}),
        ("other configuration manifest", "does not match the retained checkpoint", {"config-backup": wrong_manifest}),
        ("substituted independently valid exposure", "does not match the retained checkpoint", {"exposure-backup": unrelated}),
        ("wrong retained digest", "checkpoint pin mismatch", {"checkpoint-sha256": "0" * 64}),
        ("ambiguous checkpoint", "duplicate key", {"checkpoint": duplicate_checkpoint,
                                                  "checkpoint-sha256": file_digest(duplicate_checkpoint)}),
        ("wrong inspector digest", "inspector source pin mismatch", {"inspector-sha256": "0" * 64}),
        ("baseline substitution", "baseline fingerprint mismatch", {"baseline": wrong_baseline}),
        ("wrong store binding", "store fingerprint", {"checkpoint": wrong_store_checkpoint, "checkpoint-sha256": wrong_store_pin}),
    ]:
        blocked = invoke(case, rejected, 2, **changes)
        require(blocked["status"] == "blocked" and reason in blocked["error"], f"{case}: wrong failure: {blocked}")
        require(not rejected.exists(), f"{case}: unexpected staging")

    dependency = exposure_tools / "TrainingInventory.py"
    dependency.write_bytes(dependency.read_bytes() + b"\n")
    blocked = invoke("changed inspector dependency", rejected, 2)
    require("unrecognized inspector source" in blocked["error"] and not rejected.exists(), "dependency mismatch accepted")

    overlap = installation / "must-stay-absent"
    require("overlaps" in invoke("installation overlap", overlap, 2)["error"], "installation overlap accepted")
    require(not overlap.exists(), "installation overlap produced staging")
    collision = invoke("existing destination", staged, 2)
    require("already exists" in collision["error"], "existing destination accepted")
    require(receipt == json.loads((staged / "Pairing.json").read_bytes()), "existing pair was modified")
    require(retained_pins == {path: file_digest(path) for path in retained}, "retained inputs changed")

    return {
        "status": "synthetic_smoke_passed", "base": BASE, "inspector_revision": INSPECTOR,
        "inspector_sha256": inspector_pin, "program_sha256": file_digest(HERE / CLI),
        "python": sys.version.split()[0], "cases": calls,
    }


def main():
    parser = argparse.ArgumentParser(description="Exercise paired recovery using generated inputs only")
    parser.add_argument("--repo", type=Path, required=True)
    args = parser.parse_args()
    run = Path(tempfile.mkdtemp(prefix="paired-smoke-"))
    result = exercise(args.repo.resolve(strict=True), run)
    put(run / "SmokeResult.json", result)
    print(json.dumps({"run": str(run), "status": result["status"], "cases": len(result["cases"])}))


if __name__ == "__main__":
    main()
