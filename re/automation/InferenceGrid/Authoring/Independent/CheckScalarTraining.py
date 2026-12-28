# SPDX-License-Identifier: MIT
"""Exercise CompareScalarTraining with generated custody records only."""

from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time


def file_pin(path):
    return sha256(path.read_bytes()).hexdigest()


def write_scalar(root, sources):
    from ScalarExposure import Add, Ledger, Seal

    with closing(Ledger(root)) as db:
        with db:
            Add(db, sources, "synthetic-process-check")
        Seal(root, db)
    seal = root / "ScalarExposure.json"
    return root / "ScalarExposure.sqlite3", seal


def write_exposure(path, overlap, other_namespace, held_only):
    from BackupExposure import canonical
    from TrainingInventory import TrainingPin

    active_tokens = ["archive:" + overlap, "resolved:" + other_namespace]
    baseline = {
        "control_exposure_version": 2,
        "registry": {"rules": {
            "active-rule": {"worker": "active"},
            "second-rule": {"worker": "second"},
            "held-rule": {"worker": "held"},
        }},
        "held": {"held": "synthetic hold"},
        "exposures": {"active": TrainingPin(active_tokens), "second": TrainingPin(["source:" + held_only])},
        "native_acceptance": "not_established",
    }
    payload = canonical(baseline)
    identity = sha256(payload).hexdigest()
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript(
            """
            CREATE TABLE exposure(worker TEXT, token TEXT, owner TEXT, PRIMARY KEY(worker, token));
            CREATE TABLE frozen(identity TEXT PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE refused(baseline TEXT, slot TEXT, reason TEXT, PRIMARY KEY(baseline, slot));
            """
        )
        db.executemany(
            "INSERT INTO exposure VALUES (?, ?, 'training')",
            [("active", token) for token in active_tokens] + [("held", "archive:" + held_only), ("second", "source:" + held_only)],
        )
        db.execute("INSERT INTO frozen VALUES (?, ?)", (identity, payload.decode("utf-8")))
    return identity


def store_pin(path):
    from BackupExposure import store_digest

    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        return store_digest(db, time.monotonic() + 10)


def compare(tool, root, inputs):
    command = [sys.executable, "-IB", str(tool)]
    for name, value in inputs.items():
        command.extend(("--" + name, str(value)))
    return subprocess.run(command, cwd=root, capture_output=True, timeout=30, check=False)


def expect_refusal(label, result):
    if result.returncode != 3 or result.stdout:
        raise AssertionError(
            f"{label}: expected exit 3 and empty stdout, got "
            f"{result.returncode}, stdout={result.stdout!r}, stderr={result.stderr!r}"
        )


def exercise(tool, root):
    from ScalarExposure import Add, Ledger

    overlap = sha256(b"synthetic active archive").hexdigest()
    other_namespace = sha256(b"synthetic resolved features").hexdigest()
    held_only = sha256(b"synthetic held archive").hexdigest()
    scalar, seal = write_scalar(root, (overlap, other_namespace, held_only))
    exposure = root / "Training.sqlite3"
    baseline_pin = write_exposure(exposure, overlap, other_namespace, held_only)
    inputs = {
        "scalar": scalar,
        "scalar-sha256": file_pin(scalar),
        "seal": seal,
        "seal-sha256": file_pin(seal),
        "exposure": exposure,
        "exposure-sha256": file_pin(exposure),
        "baseline-sha256": baseline_pin,
        "store-sha256": store_pin(exposure),
    }
    result = compare(tool, root, inputs)
    if result.returncode != 0:
        raise AssertionError(f"positive comparison exited {result.returncode}: {result.stderr!r}")
    report = json.loads(result.stdout)
    expected_counts = {
        "observed": 3,
        "active_workers": 2,
        "held_workers": 1,
        "present_any_active": 1,
        "present_all_active": 0,
        "missing_from_all_active": 2,
    }
    for key, expected in expected_counts.items():
        actual = report.get(key)
        if type(actual) is not int or actual != expected:
            raise AssertionError(f"{key}: expected {expected}, got {actual!r}")
    if report.get("capture_authorized") is not False:
        raise AssertionError("expected capture_authorized=false")

    expect_refusal(
        "stale scalar pin",
        compare(tool, root, inputs | {"scalar-sha256": "0" * 64}),
    )

    expect_refusal("wrong store pin", compare(tool, root, inputs | {"store-sha256": "0" * 64}))
    expect_refusal("wrong baseline", compare(tool, root, inputs | {"baseline-sha256": "0" * 64}))

    stale = root / "StaleTraining.sqlite3"
    copyfile(exposure, stale)
    with closing(sqlite3.connect(stale)) as db, db:
        db.execute(
            "UPDATE exposure SET token=? WHERE worker=? AND token=? AND owner='training'",
            ("archive:" + sha256(b"synthetic changed archive").hexdigest(), "active", "archive:" + overlap),
        )
    stale_file_pin, stale_store_pin = file_pin(stale), store_pin(stale)
    if stale_file_pin == inputs["exposure-sha256"] or stale_store_pin == inputs["store-sha256"]:
        raise AssertionError("stale training fixture did not change both snapshot pins")
    expect_refusal(
        "stale training rows with fresh snapshot pins",
        compare(tool, root, inputs | {
            "exposure": stale,
            "exposure-sha256": stale_file_pin,
            "store-sha256": stale_store_pin,
        }),
    )

    companion = exposure.with_name(exposure.name + "-wal")
    companion.touch()
    try:
        expect_refusal("exposure companion", compare(tool, root, inputs))
    finally:
        companion.unlink()

    with closing(Ledger(root)) as db, db:
        Add(db, [sha256(b"synthetic unsealed archive").hexdigest()], "synthetic-process-check")
    expect_refusal("unsealed scalar ledger row", compare(tool, root, inputs | {"scalar-sha256": file_pin(scalar)}))

    print(json.dumps(expected_counts | {
        "capture_authorized": False,
        "refusals": ["stale_scalar_pin", "wrong_store_pin", "wrong_baseline", "stale_training_rows", "exposure_companion", "unsealed_scalar_row"],
    }, sort_keys=True))


def main():
    siblings = Path(__file__).resolve().parent
    tool = siblings / "CompareScalarTraining.py"
    sys.path.insert(0, str(siblings))
    with TemporaryDirectory(prefix="scalar-training-smoke-") as directory:
        exercise(tool, Path(directory).resolve())


if __name__ == "__main__":
    main()
