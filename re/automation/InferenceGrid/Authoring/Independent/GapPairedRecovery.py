# SPDX-License-Identifier: MIT

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from GapRecoveryRehearsal import absolute, hex_pin, parse, pin, read_regular, run

CHECKPOINT_FIELDS = {"manifest_sha256", "file_sha256", "baseline_sha256", "store_sha256"}
INSPECTOR_FILES = {
    "InspectExposureBackup.py": "aa213978e6580d0c83e2b3b77f39a7312de9a14d8189cdf0dca54c407346a1a7",
    "BackupExposure.py": "69c51db18fe4a6899f8dc465a6b276056ff99d44386784c30e4d30fb5e3eb7ff",
    "ExposureSchema.py": "2e976ef3c8c4e2ea81ffabe80dd619165a235b98afdc87121e5bf7f753291fc4",
    "TrainingInventory.py": "b8ee924d6f9916664c2c677b28569b1dc8a5cc30a08cfc8aa7d9137740476e8f",
}


def canonical_path(value):
    path = absolute(str(value))
    if path.resolve(strict=True) != path:
        raise ValueError(f"redirected path: {path}")
    return path


def regular_file(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"regular file required: {path}")
    return path


def file_pin(path):
    with regular_file(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def overlaps(first, second):
    return first.is_relative_to(second) or second.is_relative_to(first)


def inspect_exposure(inspector, source, timeout, backup, baseline, checkpoint):
    if inspector.name != "InspectExposureBackup.py":
        raise ValueError("unexpected inspector name")
    with tempfile.TemporaryDirectory(prefix="paired-inspector-") as directory:
        root = Path(directory).resolve()
        for name, expected in INSPECTOR_FILES.items():
            raw = source if name == inspector.name else read_regular(canonical_path(inspector.parent / name))
            if pin(raw) != expected:
                raise ValueError(f"unrecognized inspector source: {name}")
            (root / name).write_bytes(raw)
        result = subprocess.run(
            [
                sys.executable, "-ISB", str(root / inspector.name),
                "--backup", str(backup), "--file-sha256", checkpoint["file_sha256"],
                "--baseline", str(baseline), "--baseline-sha256", checkpoint["baseline_sha256"],
                "--store-sha256", checkpoint["store_sha256"], "--timeout", str(timeout),
            ],
            cwd=root, capture_output=True, timeout=timeout + 5,
        )
    if result.returncode:
        detail = (result.stderr or result.stdout).decode("utf-8", errors="replace").strip()
        raise ValueError(f"exposure inspector exited {result.returncode}: {detail}")
    expected = {
        "sha256": checkpoint["file_sha256"],
        "baseline_sha256": checkpoint["baseline_sha256"],
        "store_sha256": checkpoint["store_sha256"],
        "eligibility": "not_assessed",
        "recovery": "not_assessed",
        "freshness": "not_assessed",
    }
    receipt = parse(result.stdout)
    if any(receipt.get(key) != value for key, value in expected.items()):
        raise ValueError("exposure inspector receipt differs from the expected offline result")
    return expected


def stage(args):
    if not hex_pin(args.checkpoint_sha256) or not hex_pin(args.inspector_sha256):
        raise ValueError("checkpoint and inspector pins must be lowercase SHA-256")
    if not 0 < args.timeout <= 60:
        raise ValueError("inspection timeout must be greater than zero and at most 60 seconds")

    checkpoint_path = canonical_path(args.checkpoint)
    backup_dir = canonical_path(args.config_backup)
    exposure = regular_file(canonical_path(args.exposure_backup))
    baseline = regular_file(canonical_path(args.baseline))
    inspector = canonical_path(args.inspector)
    installation = canonical_path(args.installation_root)
    if not backup_dir.is_dir() or not installation.is_dir():
        raise ValueError("configuration backup and installation reference must be directories")
    requested = absolute(str(args.destination))
    destination = canonical_path(requested.parent) / requested.name
    if os.path.lexists(destination):
        raise ValueError("destination already exists")

    inputs = (checkpoint_path, backup_dir, exposure, baseline, inspector)
    if any(overlaps(installation, path) for path in inputs):
        raise ValueError("retained inputs must be outside the installation reference")
    if any(overlaps(destination, path) for path in (*inputs, installation)):
        raise ValueError("destination overlaps retained inputs or the installation reference")

    checkpoint_bytes = read_regular(checkpoint_path)
    if pin(checkpoint_bytes) != args.checkpoint_sha256:
        raise ValueError("independently retained checkpoint pin mismatch")
    checkpoint = parse(checkpoint_bytes)
    if set(checkpoint) != CHECKPOINT_FIELDS or not all(hex_pin(value) for value in checkpoint.values()):
        raise ValueError("checkpoint must contain the four lowercase SHA-256 fingerprints")

    manifest = canonical_path(backup_dir / "Manifest.json")
    if pin(read_regular(manifest)) != checkpoint["manifest_sha256"]:
        raise ValueError("configuration manifest does not match the retained checkpoint")
    if file_pin(exposure) != checkpoint["file_sha256"]:
        raise ValueError("exposure snapshot does not match the retained checkpoint")

    inspector_source = read_regular(inspector)
    if pin(inspector_source) != args.inspector_sha256:
        raise ValueError("inspector source pin mismatch")
    exposure_receipt = inspect_exposure(
        inspector, inspector_source, args.timeout, exposure, baseline, checkpoint,
    )

    config_receipt = run(manifest, checkpoint["manifest_sha256"], installation, destination)
    staged = destination / "exposure.sqlite"
    with regular_file(exposure).open("rb") as source, staged.open("xb") as target:
        shutil.copyfileobj(source, target, 1024 * 1024)
    if file_pin(staged) != checkpoint["file_sha256"]:
        raise ValueError("staged exposure snapshot does not match the retained checkpoint")

    receipt = {
        "status": "paired_staging_verified",
        "checkpoint_sha256": args.checkpoint_sha256,
        "inspector_sha256": args.inspector_sha256,
        "configuration": config_receipt,
        "exposure": exposure_receipt,
    }
    pending = destination / ".Pairing.json.pending"
    with pending.open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    pending.rename(destination / "Pairing.json")
    return receipt


def main():
    parser = argparse.ArgumentParser(
        description="Verify a retained checkpoint pair and stage it for offline research",
        allow_abbrev=False,
    )
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--checkpoint-sha256", required=True)
    parser.add_argument("--config-backup", type=Path, required=True)
    parser.add_argument("--exposure-backup", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--inspector", type=Path, required=True)
    parser.add_argument("--inspector-sha256", required=True)
    parser.add_argument("--installation-root", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=10)
    try:
        receipt = stage(parser.parse_args())
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError,
            subprocess.TimeoutExpired) as error:
        print(json.dumps({"status": "blocked", "error": str(error)}))
        return 2
    print(json.dumps(receipt))
    return 0


if __name__ == "__main__":
    sys.exit(main())
