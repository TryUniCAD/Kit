import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tarfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    if output.exists() or output.is_relative_to(root):
        raise ValueError("choose unused external authored source snapshot")
    stage = root / "re/CadCampaign20261204/FusionScaleSemantics/StrictGate"
    register = json.loads((stage / "Register.json").read_bytes())
    paths = sorted(register["production_paths"] + register["integration_paths"])
    overlays = {name: (root / name).read_bytes() for name in paths}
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
        path.relative_to(output).as_posix(): digest(path)
        for directory in ("src", "Cli", "tests")
        for path in (output / directory).rglob("*")
        if path.is_file() and path.suffix != ".pyc" and "__pycache__" not in path.parts
    }
    if any((root / name).read_bytes() != value for name, value in overlays.items()):
        raise ValueError("approved candidate changed during snapshot")
    custody = {
        "schema": 1,
        "accepted_base_revision": revision,
        "git_archive_sha256": hashlib.sha256(archive).hexdigest(),
        "archive_contains": [
            "authored src",
            "Cli",
            "tests",
            "pyproject.toml",
            "uv.lock",
        ],
        "production_overlays": {
            name: digest(root / name) for name in register["production_paths"]
        },
        "test_overlays": {
            name: digest(root / name) for name in register["integration_paths"]
        },
        "files": files,
        "research_inputs_symlink": str(root / "re"),
        "vendor_runtime_or_software_copied": False,
    }
    (output / "SourceCustody.json").write_text(
        json.dumps(custody, sort_keys=True, indent=2) + "\n"
    )
    print(
        json.dumps(
            {
                "snapshot": str(output),
                "source_files": sum(name.startswith("src/") for name in files),
                "production_overlays": len(custody["production_overlays"]),
                "test_overlays": len(custody["test_overlays"]),
                "custody_sha256": digest(output / "SourceCustody.json"),
            }
        )
    )


if __name__ == "__main__":
    main()
