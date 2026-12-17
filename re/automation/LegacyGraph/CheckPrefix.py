# SPDX-License-Identifier: MIT
"""Replay legacy part identities against pinned corpus blobs without native execution."""
import json
import sys
from pathlib import Path
from hashlib import sha256
from argparse import ArgumentParser

root = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(root/"src"), str(root/"re/automation")]
from SolidworksReader import load_manifest, read_tree, pinned_asset, read_pinned_blob, open_blob_batch
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import SldprtArchive
from LegacyGraph.PartPrefix import Observe, Prefix


def Check(output):
    manifest, raw = load_manifest(root/"re/automation/Corpus.json")
    entries = read_tree(root, manifest["source_revision"])
    parts, excluded = {}, {}
    previous = None
    refusals = 0
    with open_blob_batch(root) as process:
        for record in manifest["assets"]:
            if record["kind"] != "native" or record["format"] != "sldprt":
                continue
            path = record["path"]
            asset = pinned_asset(manifest, entries, path)
            archive = SldprtArchive.from_bytes(read_pinned_blob(process, asset))
            if ContainerMo(archive.streams) != 14000:
                excluded[path] = ContainerMo(archive.streams)
                continue
            observation = Observe(archive)
            parts[path] = dict(asset_sha256=asset["sha256"], **observation)
            header = archive.require(observation["stream"] + "-ModelHeader")
            config = archive.require(observation["stream"])
            bad = [(header[:-1], config), (header, config[:observation["name_end"]]), (header, config[:observation["name_end"] - 1]),
                   (header, config[:26] + b"\0\0" + config[28:])]
            if previous and previous[0] != observation["name_sha256"]:
                bad.append((header, previous[1]))
            previous = observation["name_sha256"], config
            for other_header, other_config in bad:
                try:
                    Prefix(other_header, other_config)
                except ValueError:
                    refusals += 1
                else:
                    raise ValueError(f"false legacy link for {path}")
    if not parts:
        raise ValueError("no legacy part evidence")
    result = dict(source_revision=manifest["source_revision"], manifest_sha256=sha256(raw).hexdigest(),
                  reader_sha256=sha256(Path(__file__).with_name("PartPrefix.py").read_bytes()).hexdigest(),
                  parts=parts, excluded=excluded, refusals=refusals,
                  portable_complete=False, native_acceptance="not_established")
    with output.open("xb") as target:
        target.write((json.dumps(result, sort_keys=True, indent=2) + "\n").encode())
    print(len(parts), len(excluded), refusals, sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("output", type=Path)
    Check(parser.parse_args().output)
