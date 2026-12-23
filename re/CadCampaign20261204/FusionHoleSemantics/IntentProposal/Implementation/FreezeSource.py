import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile


def digest(value):
    return hashlib.sha256(value).hexdigest()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    if output.exists() or output.is_relative_to(root):
        raise ValueError("choose unused external authored source snapshot")
    stage = root / "re/CadCampaign20261204/FusionHoleSemantics/IntentProposal"
    register = json.loads((stage / "Register.json").read_bytes())
    names = sorted(register["production_paths"] + register["integration_paths"])
    if (
        len(register["production_paths"]) != 23
        or len(register["integration_paths"]) != 4
    ):
        raise ValueError("approved hole production and test roster differs")
    live = {name: (root / name).read_bytes() for name in names}
    overlays = dict(live)
    shared = {}
    for name in (
        "src/interchange/__init__.py",
        "tests/Interchange/Document/DocumentTests.py",
    ):
        text = overlays[name].decode()
        lines = (
            "from interchange.Features.FeatureOffsetPlane import OffsetPlane\n",
            (
                "    OffsetPlane,\n"
                if name.startswith("src/")
                else "            OffsetPlane,\n"
            ),
        )
        for line in lines:
            if text.count(line) != 1:
                raise ValueError(
                    "expected exact peer OffsetPlane-only insertion differs"
                )
            text = text.replace(line, "")
        overlays[name] = text.encode()
        shared[name] = {
            "live_combined_sha256": digest(live[name]),
            "isolated_hole_stage_sha256": digest(overlays[name]),
            "removed_exact_peer_lines": list(lines),
            "live_checkout_modified": False,
            "preserved_accepted_or_peer_registry_expectations": [
                "ThinExtrude",
                "BoundMove",
                "BoundHole",
            ],
        }
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
    archive = subprocess.check_output(
        [
            "git",
            "archive",
            revision,
            "src",
            "Cli",
            "tests",
            "pyproject.toml",
            "uv.lock",
        ],
        cwd=root,
    )
    output.mkdir()
    with tarfile.open(fileobj=io.BytesIO(archive)) as source:
        source.extractall(output, filter="data")
    for name, value in overlays.items():
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(value)
    (output / "re").symlink_to(root / "re", target_is_directory=True)
    files = {
        path.relative_to(output).as_posix(): digest(path.read_bytes())
        for directory in ("src", "Cli", "tests")
        for path in (output / directory).rglob("*")
        if path.is_file() and path.suffix != ".pyc" and "__pycache__" not in path.parts
    }
    if any((root / name).read_bytes() != value for name, value in live.items()):
        raise ValueError("approved candidate changed during snapshot")
    custody = {
        "schema": 1,
        "accepted_base_revision": revision,
        "git_archive_sha256": digest(archive),
        "archive_contains": [
            "authored src",
            "Cli",
            "tests",
            "pyproject.toml",
            "uv.lock",
        ],
        "production_overlays": {
            name: digest(overlays[name]) for name in register["production_paths"]
        },
        "test_overlays": {
            name: digest(overlays[name]) for name in register["integration_paths"]
        },
        "live_candidate_paths": {name: digest(value) for name, value in live.items()},
        "shared_stage_isolation": shared,
        "files": files,
        "research_inputs_symlink": str(root / "re"),
        "vendor_runtime_or_software_copied": False,
        "native_or_proprietary_cad_copied": False,
        "frozen_cli_has_no_fake_git_checkout": True,
    }
    raw = (json.dumps(custody, sort_keys=True, indent=2) + "\n").encode()
    (output / "SourceCustody.json").write_bytes(raw)
    print(
        json.dumps(
            {
                "snapshot": str(output),
                "source_files": sum(name.startswith("src/") for name in files),
                "production_overlays": len(custody["production_overlays"]),
                "test_overlays": len(custody["test_overlays"]),
                "custody_sha256": digest(raw),
            }
        )
    )


if __name__ == "__main__":
    main()
