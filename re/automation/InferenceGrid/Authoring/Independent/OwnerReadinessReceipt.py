# SPDX-License-Identifier: MIT
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile


KIT_REVISION = "5f23e121926e6915d2e0801024ef7b7d2a641dc5"
INDEPENDENT = "re/automation/InferenceGrid/Authoring/Independent"
CLI = f"{INDEPENDENT}/IndependentRules.py"
SOURCE_FILES = (
    CLI,
    f"{INDEPENDENT}/FrozenReadiness.py",
    f"{INDEPENDENT}/ExposureSchema.py",
    f"{INDEPENDENT}/InspectExposureBackup.py",
    f"{INDEPENDENT}/BackupExposure.py",
    f"{INDEPENDENT}/TrainingInventory.py",
    "re/automation/Records.py",
    "re/automation/NativeAcceptance/Records.py",
    "re/automation/NativeAcceptance/WindowsSnapshot.py",
)
NO_AUTHORITY = ("eligibility", "authorization", "native_acceptance")
CHUNK_SIZE = 1024 * 1024


def digest_argument(value):
    if re.fullmatch(r"[a-f0-9]{64}", value) is None:
        raise argparse.ArgumentTypeError("expected lowercase SHA-256")
    return value


def file_stamp(path):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & 0x400
            or path.resolve(strict=True) != path):
        raise ValueError(f"{path.name} must be a regular file without links or redirects")
    return stamp(info)


def stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def check_sidecars(path):
    suffixes = ("-wal", "-shm", "-journal")
    if path.name.lower().endswith(suffixes) or any(
        os.path.lexists(str(path) + suffix) for suffix in suffixes
    ):
        raise ValueError("use a standalone exposure backup without SQLite sidecars")


def pinned_copy(path, copy, expected, label):
    path = path.absolute()
    before = file_stamp(path)
    digest = hashlib.sha256()
    with path.open("rb") as source, copy.open("xb") as target:
        opened = stamp(os.fstat(source.fileno()))
        if opened[:4] != before[:4]:
            raise ValueError(f"{label} changed before copying")
        while block := source.read(CHUNK_SIZE):
            digest.update(block)
            target.write(block)
        after = stamp(os.fstat(source.fileno()))
    if opened != after or before != file_stamp(path):
        raise ValueError(f"{label} changed during copying")
    if digest.hexdigest() != expected:
        raise ValueError(f"{label} SHA-256 differs from the independent digest")
    copy.chmod(0o400)
    with copy.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != expected:
            raise ValueError(f"private {label} copy SHA-256 differs")


def object_pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate key in readiness JSON")
        value[key] = item
    return value


def reject_constant(_value):
    raise ValueError("nonfinite value in readiness JSON")


def check_report(raw, args):
    report = json.loads(raw, object_pairs_hook=object_pairs, parse_constant=reject_constant)
    if not isinstance(report, dict) or report.get("mode") != "owner":
        raise ValueError("readiness report must be an owner-mode object")
    if report.get("status") != "metadata_checked" or report.get("issues") != []:
        raise ValueError("readiness report has outstanding issues or lacks metadata_checked status")
    if report.get("held_slots") != {}:
        raise ValueError("readiness report has held slots or lacks the hold roster")
    if any(report.get(field) != "not_established" for field in NO_AUTHORITY):
        raise ValueError("readiness report has invalid eligibility, authorization or native acceptance")
    expected = {
        "baseline": args.baseline_sha256,
        "expected_snapshot_sha256": args.snapshot_sha256,
        "snapshot_sha256": args.snapshot_sha256,
        "expected_backup_sha256": args.backup_sha256,
        "expected_pin_observations_sha256": args.observations_sha256,
        "pin_observations_sha256": args.observations_sha256,
        "training_inventory": "matches_frozen_baseline",
    }
    if any(report.get(field) != value for field, value in expected.items()):
        raise ValueError("readiness report does not bind the independent pins and training inventory")

    count = report.get("frozen_pin_count")
    coverage = report.get("pin_observation_coverage")
    counts = {
        "frozen_paths": count, "observed_paths": count, "covered_paths": count,
        "matching_paths": count, "missing_paths": 0, "unexpected_paths": 0,
    }
    if (type(count) is not int or count < 1 or not isinstance(coverage, dict)
            or set(coverage) != set(counts) | {"digest_matches"}
            or coverage["digest_matches"] is not True
            or any(type(coverage[key]) is not int or coverage[key] != value for key, value in counts.items())):
        raise ValueError("readiness report lacks full digest-verified observation coverage")


def pinned_cli(repository, root):
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env["GIT_NO_LAZY_FETCH"] = "1"
    for name in SOURCE_FILES:
        result = subprocess.run(
            ["git", "--no-optional-locks", "--no-replace-objects", "-C", str(repository),
             "cat-file", "blob", f"{KIT_REVISION}:{name}"],
            env=env, capture_output=True, timeout=15, check=False,
        )
        if result.returncode:
            raise ValueError(f"cannot export pinned readiness source {name} from the local Git objects")
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(result.stdout)
    return root / CLI


def replay(args, root, copies):
    cli = pinned_cli(args.kit_repo.absolute(), root / "Source")
    report = root / "Replay.json"
    backup, snapshot, observations, _ = copies
    env = os.environ.copy()
    for key in ("TMP", "TEMP", "TMPDIR"):
        env[key] = str(root)
    result = subprocess.run(
        [sys.executable, "-E", "-s", "-S", "-B", str(cli), str(backup.parent),
         "--output", str(report), "readiness", args.baseline_sha256, str(snapshot),
         "--snapshot-sha256", args.snapshot_sha256, "--immutable-copy",
         "--backup-sha256", args.backup_sha256, "--owner-mode",
         "--pin-observations", str(observations),
         "--pin-observations-sha256", args.observations_sha256],
        cwd=root, env=env, capture_output=True, timeout=60, check=False,
    )
    if result.returncode == 3:
        raise ValueError("recomputed owner-mode readiness is held")
    if result.returncode != 0 or result.stderr:
        raise ValueError(f"pinned owner-mode readiness failed (exit {result.returncode})")
    if json.loads(result.stdout) != {"status": "metadata_checked", "baseline": args.baseline_sha256}:
        raise ValueError("unexpected pinned owner-mode readiness result")
    check_sidecars(backup)
    return report.read_bytes()


def publish(output, receipt):
    raw = (json.dumps(receipt, sort_keys=True, indent=2) + "\n").encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".receipt-", delete=False) as target:
        temporary = Path(target.name)
        try:
            target.write(raw)
            target.flush()
            os.fsync(target.fileno())
            target.close()
            os.link(temporary, output)
        finally:
            target.close()
            temporary.unlink(missing_ok=True)


def bind(args):
    output = args.output.absolute()
    parent = output.parent.resolve(strict=True)
    if (output.suffix.lower() != ".json" or parent != output.parent
            or (hasattr(os.path, "isreserved") and os.path.isreserved(output.name))
            or os.path.lexists(output)):
        raise ValueError("use a fresh JSON receipt path in a private directory")
    check_sidecars(args.backup.absolute())
    pins = {
        "backup": args.backup_sha256, "snapshot": args.snapshot_sha256,
        "observations": args.observations_sha256, "readiness": args.readiness_sha256,
    }
    with tempfile.TemporaryDirectory(prefix="replay-", dir=parent) as directory:
        root = Path(directory).resolve()
        (root / "Store").mkdir()
        copies = tuple(root / name for name in (
            "Store/Exposure.sqlite3", "Snapshot.json", "Observations.json", "OriginalReadiness.json",
        ))
        for (label, expected), copy in zip(pins.items(), copies, strict=True):
            pinned_copy(getattr(args, label), copy, expected, label)
        check_sidecars(args.backup.absolute())
        original = copies[-1].read_bytes()
        check_report(original, args)
        if replay(args, root, copies) != original:
            raise ValueError("recomputed readiness bytes differ from the independently pinned report")
        for (label, expected), copy in zip(pins.items(), copies, strict=True):
            with copy.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                    raise ValueError(f"private {label} copy changed during readiness replay")
        check_sidecars(args.backup.absolute())

    receipt = {
        "schema": "kit-owner-readiness-receipt/v1",
        "kit_revision": KIT_REVISION,
        "baseline_sha256": args.baseline_sha256,
        **{f"{label}_sha256": value for label, value in pins.items()},
        **dict.fromkeys(NO_AUTHORITY, "not_established"),
    }
    publish(output, receipt)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description="Bind independently pinned offline owner readiness metadata.")
    parser.add_argument("--kit-repo", required=True, type=Path, help="trusted local Git checkout with the pinned commit")
    parser.add_argument("--baseline-sha256", required=True, type=digest_argument)
    for label in ("snapshot", "backup", "observations", "readiness"):
        parser.add_argument(f"--{label}", required=True, type=Path)
        parser.add_argument(f"--{label}-sha256", required=True, type=digest_argument)
    parser.add_argument("--output", required=True, type=Path)
    try:
        seen = set()
        for token in sys.argv[1:]:
            option = token.partition("=")[0]
            if option.startswith("--"):
                if option in seen:
                    parser.error(f"repeated option {option}")
                seen.add(option)
        bind(parser.parse_args())
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError) as error:
        parser.exit(1, f"receipt refused: {error}\n")


if __name__ == "__main__":
    main()
