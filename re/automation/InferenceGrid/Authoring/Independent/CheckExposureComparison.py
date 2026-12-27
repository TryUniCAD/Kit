# SPDX-License-Identifier: MIT
"""Check two synthetic WAL-mode backup images at the process boundary."""

import hashlib, json, sqlite3, subprocess, sys, tempfile
from pathlib import Path
from contextlib import closing

helper = Path(__file__).resolve().with_name("CompareExposureBackups.py")
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    a, b = root / "a.sqlite", root / "b.sqlite"
    schema = """CREATE TABLE exposure(worker TEXT, token TEXT, owner TEXT, PRIMARY KEY(worker, token));
    CREATE TABLE frozen(identity TEXT PRIMARY KEY, payload TEXT NOT NULL);
    CREATE TABLE refused(baseline TEXT, slot TEXT, reason TEXT, PRIMARY KEY(baseline, slot));"""
    for path in (a, b):
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript(schema)
    with closing(sqlite3.connect(a)) as db, db:
        db.executemany(
            "insert into exposure values (?,?,?)",
            [("w", "t", "training"), ("w", "v", "owner"), ("w", "r", "old")],
        )
        db.executemany("insert into frozen values (?,?)", [("missing", "payload"), ("changed", "old")])
        db.executemany(
            "insert into refused values (?,?,?)",
            [
                ("b", "@projection/one", "pending"),
                ("b", "@projection/two", "complete"),
                ("b", "@projection/three", "complete"),
                ("b", "four", "complete"),
            ],
        )
    with closing(sqlite3.connect(b)) as db, db:
        db.execute("insert into exposure values (?,?,?)", ("w", "r", "new"))
        db.execute("insert into frozen values (?,?)", ("changed", "new"))
        db.executemany(
            "insert into refused values (?,?,?)",
            [("b", "@projection/one", "complete"), ("b", "@projection/two", "pending")],
        )
    pin = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    args = [
        sys.executable,
        "-IB",
        str(helper),
        "--a",
        str(a),
        "--a-sha256",
        pin(a),
        "--b",
        str(b),
        "--b-sha256",
        pin(b),
    ]
    run = subprocess.run(args, capture_output=True, text=True, timeout=10, check=True)
    result = json.loads(run.stdout)
    expected = {
        "exposure_missing_training": 1,
        "exposure_missing_validation": 1,
        "exposure_reassigned": 1,
        "frozen_missing": 1,
        "frozen_payload_changed": 1,
        "event_missing_complete": 1,
        "event_missing_other_refusal": 1,
        "event_pending_to_complete": 1,
        "event_complete_to_pending": 1,
    }
    assert all(result[k] == v for k, v in expected.items())
    assert not any(word in run.stdout for word in ('"owner"', '"old"', '"w"'))
    reverse = args[:3] + args[7:] + args[3:7]
    reverse[3], reverse[5], reverse[7], reverse[9] = "--a", "--a-sha256", "--b", "--b-sha256"
    inverse = json.loads(subprocess.check_output(reverse, timeout=10))
    assert inverse["frozen_missing"] == inverse["exposure_missing_training"] == 0
    assert inverse["exposure_reassigned"] == 1
    assert not list(root.glob("*-wal")) and not list(root.glob("*-shm"))
    bad = args.copy()
    bad[bad.index("--a-sha256") + 1] = "0" * 64
    assert subprocess.run(bad, capture_output=True, timeout=10).returncode != 0
    Path(str(a) + "-wal").write_bytes(b"synthetic")
    assert subprocess.run(args, capture_output=True, timeout=10).returncode != 0
    print("synthetic process smoke passed: directional deltas, privacy, pin mismatch, sidecar rejection")
