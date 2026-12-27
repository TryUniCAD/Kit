# SPDX-License-Identifier: MIT
import json, sqlite3, subprocess, sys, tempfile
from contextlib import closing
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from TrainingInventory import TrainingPin
from BackupExposure import canonical

if not __debug__:
    raise RuntimeError("run the exercise without Python optimization")

root = Path(__file__).parent
if len(sys.argv) > 1:
    db = sqlite3.connect(sys.argv[2], isolation_level=None)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA wal_autocheckpoint=0")
    db.executescript(
        "CREATE TABLE exposure (worker TEXT, token TEXT, owner TEXT, PRIMARY KEY(worker, token)); CREATE TABLE frozen (identity TEXT PRIMARY KEY, payload TEXT NOT NULL); CREATE TABLE refused (baseline TEXT, slot TEXT, reason TEXT, PRIMARY KEY(baseline, slot));"
    )
    db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    record = json.loads(Path(sys.argv[3]).read_text())
    identity = sha256(canonical(record)).hexdigest()
    db.execute("BEGIN IMMEDIATE")
    db.executemany(
        "INSERT INTO exposure VALUES (?, ?, ?)",
        [
            ("worker", "train-a", "training"),
            ("worker", "train-b", "training"),
            ("worker", "case-a", "owner-a"),
        ],
    )
    db.execute("INSERT INTO frozen VALUES (?, ?)", (identity, json.dumps(record)))
    db.executemany(
        "INSERT INTO refused VALUES (?, ?, ?)",
        [
            (identity, "@projection/owner-a", "pending"),
            (identity, "slot-a", "refused"),
            (identity, "@projection/owner-b", "complete"),
            (identity, "@projection/report/" + "f" * 64, "complete"),
        ],
    )
    db.execute("COMMIT")
    print("ready", flush=True)
    sys.stdin.readline()
    db.close()
    sys.exit()

with tempfile.TemporaryDirectory(prefix="exposure-smoke-") as name:
    d = Path(name)
    record = {
        "registry": {"rules": {"rule": {"worker": "worker"}}},
        "held": {},
        "exposures": {"worker": TrainingPin(["train-a", "train-b"])},
    }
    baseline = d / "baseline.json"
    baseline.write_text(json.dumps(record), encoding="utf-8")
    identity = sha256(canonical(record)).hexdigest()
    expected = {
        "exposure": sorted(
            [
                ("worker", "train-a", "training"),
                ("worker", "train-b", "training"),
                ("worker", "case-a", "owner-a"),
            ]
        ),
        "frozen": [(identity, json.dumps(record))],
        "refused": sorted(
            [
                (identity, "@projection/owner-a", "pending"),
                (identity, "slot-a", "refused"),
                (identity, "@projection/owner-b", "complete"),
                (identity, "@projection/report/" + "f" * 64, "complete"),
            ]
        ),
    }
    pin = sha256(canonical(expected)).hexdigest()
    writer = subprocess.Popen(
        [sys.executable, "-B", __file__, "writer", str(d / "source.sqlite"), str(baseline)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert writer.stdout.readline().strip() == "ready"
        assert (d / "source.sqlite-wal").stat().st_size > 0
        args = [
            sys.executable,
            "-B",
            str(root / "BackupExposure.py"),
            "--source",
            str(d / "source.sqlite"),
            "--output",
            str(d / "backup.sqlite"),
            "--baseline",
            str(baseline),
            "--baseline-sha256",
            identity,
            "--store-sha256",
            pin,
        ]
        ok = subprocess.run(args, capture_output=True, text=True, timeout=15, check=True)
        result = json.loads(ok.stdout)
        assert result["sha256"] == sha256((d / "backup.sqlite").read_bytes()).hexdigest()
        assert result["eligibility"] == "not_assessed"
        with closing(sqlite3.connect(d / "backup.sqlite")) as db:
            assert db.execute("select count(*) from exposure").fetchone() == (3,)
            assert sorted(db.execute("select baseline, slot, reason from refused")) == expected["refused"]
        repeat = subprocess.run(args, capture_output=True, text=True, timeout=15)
        assert repeat.returncode and "already exists" in repeat.stderr
        bad = args.copy()
        bad[bad.index(str(d / "backup.sqlite"))] = str(d / "bad.sqlite")
        bad[-1] = "0" * 64
        rejected = subprocess.run(bad, capture_output=True, text=True, timeout=15)
        assert rejected.returncode and not (d / "bad.sqlite").exists()
        bad_baseline = args.copy()
        bad_baseline[bad_baseline.index(str(d / "backup.sqlite"))] = str(d / "bad-baseline.sqlite")
        bad_baseline[bad_baseline.index(identity)] = "0" * 64
        rejected_baseline = subprocess.run(bad_baseline, capture_output=True, text=True, timeout=15)
        assert rejected_baseline.returncode and not (d / "bad-baseline.sqlite").exists()
        for output in (d / "source.sqlite-journal", d / "orphan.sqlite"):
            (d / "orphan.sqlite-wal").write_bytes(b"stale")
            collision = args.copy()
            collision[collision.index(str(d / "backup.sqlite"))] = str(output)
            assert subprocess.run(collision, capture_output=True, timeout=10).returncode == 1
            assert not output.exists() and (d / "orphan.sqlite-wal").read_bytes() == b"stale"
        with closing(sqlite3.connect(d / "source.sqlite", isolation_level=None)) as other:
            other.execute("CREATE TABLE unexpected(identity TEXT)")
            invalid = args.copy()
            invalid[invalid.index(str(d / "backup.sqlite"))] = str(d / "invalid.sqlite")
            refusal = subprocess.run(invalid, capture_output=True, text=True, timeout=10)
            assert (
                refusal.returncode == 1
                and "schema mismatch" in refusal.stderr
                and not (d / "invalid.sqlite").exists()
            )
        locked_path = d / "locked.sqlite"
        with closing(sqlite3.connect(locked_path, isolation_level=None)) as locked:
            locked.execute("CREATE TABLE hold (value TEXT)")
            locked.execute("BEGIN EXCLUSIVE")
            locked_args = args.copy()
            locked_args[locked_args.index(str(d / "source.sqlite"))] = str(locked_path)
            locked_args[locked_args.index(str(d / "backup.sqlite"))] = str(d / "locked-backup.sqlite")
            locked_args.extend(["--timeout", "0.5"])
            blocked = subprocess.run(locked_args, capture_output=True, text=True, timeout=5)
            assert blocked.returncode and not (d / "locked-backup.sqlite").exists()
            locked.execute("ROLLBACK")
        assert not list(d.glob(".exposure-*"))
        print(
            json.dumps(
                {
                    "wal_preserved": True,
                    "refusal_and_pending_preserved": True,
                    "completed_markers_preserved": True,
                    "independent_store_mismatch_rejected": True,
                    "exclusive_publication": True,
                    "cleanup": True,
                    "baseline_mismatch_rejected": True,
                    "lock_wait_bounded": True,
                    "output_sha256": result["sha256"],
                    "eligibility": result["eligibility"],
                }
            )
        )
    finally:
        writer.stdin.write("\n")
        writer.stdin.flush()
        writer.wait(timeout=10)
