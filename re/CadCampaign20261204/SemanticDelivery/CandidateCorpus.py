import argparse
import hashlib
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.absolute()
    if output.exists() or output.is_symlink() or output.resolve().is_relative_to(root):
        raise ValueError("choose an unused candidate corpus file outside the checkout")
    sys.path.insert(0, str(root / "re/automation"))
    from Corpus import git, open_blob_batch, read_pinned_blob, read_tree
    from FusionReader import load_manifest, pinned_asset

    revision = git(root, "rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    entries = read_tree(root, revision)
    origin = "re/CadCampaign20261204/FusionNative/CurrentResearch/Corpus.json"
    if origin not in entries:
        raise ValueError(
            "current candidate must first commit the historical manifest and all selected inputs"
        )
    original_raw = git(root, "cat-file", "blob", entries[origin])
    if (root / origin).read_bytes() != original_raw:
        raise ValueError(
            "historical manifest differs from the committed candidate input"
        )
    original, loaded_raw = load_manifest(root / origin)
    if loaded_raw != original_raw or len(original["assets"]) != 18:
        raise ValueError("historical eighteen-input corpus differs")
    paths = [asset["path"] for asset in original["assets"]]
    if len(set(paths)) != 18:
        raise ValueError("historical corpus has duplicate input paths")
    assets = []
    with open_blob_batch(root) as process:
        for path in paths:
            if (
                not path.startswith("re/CadCampaign20261204/FusionNative/Inputs/")
                or len(Path(path).parts) != 5
            ):
                raise ValueError(
                    "candidate input is outside the reviewed native control roster"
                )
            asset = pinned_asset(original, entries, path)
            data = read_pinned_blob(process, asset)
            if (root / path).read_bytes() != data:
                raise ValueError(
                    "working input differs from its committed candidate blob"
                )
            assets.append(asset)
    if (
        git(root, "rev-parse", "HEAD").decode().strip() != revision
        or (root / origin).read_bytes() != original_raw
    ):
        raise ValueError("candidate source identity changed during corpus binding")
    value = {
        "manifest_version": 1,
        "source_revision": revision,
        "scope": "eighteen unchanged native controls bound to the committed current candidate; no new native capture or acceptance",
        "historical_manifest": {
            "path": origin,
            "sha256": hashlib.sha256(original_raw).hexdigest(),
            "source_revision": original["source_revision"],
            "status": "unchanged historical evidence; not the source of the current Git tree",
        },
        "assets": assets,
    }
    encoded = (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    if len(encoded) > 32 * 1024 * 1024:
        raise ValueError("candidate corpus exceeds the existing manifest limit")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(encoded)
    print(
        json.dumps(
            {
                "output": str(output),
                "source_revision": revision,
                "assets": len(assets),
                "sha256": hashlib.sha256(encoded).hexdigest(),
                "native_calls": 0,
                "portable_complete": False,
            }
        )
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError) as error:
        print("candidate corpus refused: " + str(error), file=sys.stderr)
        raise SystemExit(1)
