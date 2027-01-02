"""Replay a retained localized projected edge and mutate its independent witnesses."""

import json
import struct
import sys
from dataclasses import replace
from pathlib import Path

root = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(root / "src"), str(root / "re/automation")]

from SolidworksReader import load_manifest, open_blob_batch, pinned_asset, read_pinned_blob, read_tree
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import NativePartModel

asset_path = (
    "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
    "CUBIERTA DE TURBINA 1.SLDPRT"
)
stream_name = "Contents/Config-0-ResolvedFeatures"
label = bytes.fromhex("fffeff06") + "Arista".encode("utf-16le")
marker_offset = 346293


def projected_handles(archive):
    model = NativePartModel(archive, None)
    sketch = next(item for item in model.sketches if item.object_id == 645)
    marker = next(item for item in sketch.markers if item.offset == marker_offset)
    return marker.ProjectedHandles


def main():
    manifest, _ = load_manifest(root / "re/automation/Corpus.json")
    asset = pinned_asset(manifest, read_tree(root, manifest["source_revision"]), asset_path)
    with open_blob_batch(root) as process:
        archive = SldprtArchive.from_bytes(read_pinned_blob(process, asset), asset_path)
    original = archive.require(stream_name)
    boundary = original.index(label, marker_offset, marker_offset + 800)
    tail = boundary + len(label)
    assert projected_handles(archive) == (4, 6)
    cases = {
        "label": (boundary + 4, "H", (ord("X"),)),
        "class": (boundary - 40, "H", (0x8123,)),
        "coordinate": (boundary - 64, "d", (0.01,)),
        "off_plane": (boundary - 48, "d", (0.01,)),
        "reversed_handles": (tail + 27, "HH", (6, 4)),
        "repeated_handle": (tail + 27, "HH", (4, 4)),
        "out_of_bounds": (tail + 29, "H", (0x7FFF,)),
        "interval": (tail + 11, "d", (0.25,)),
    }
    for case, (offset, fmt, values) in cases.items():
        changed = bytearray(original)
        struct.pack_into("<" + fmt, changed, offset, *values)
        records = tuple(
            replace(record, data=bytes(changed)) if record.name == stream_name else record
            for record in archive.records
        )
        assert projected_handles(replace(archive, records=records)) is None, case
    print(json.dumps({"asset": asset_path, "marker_offset": marker_offset, "accepted": 1,
                      "refused": list(cases)}, sort_keys=True))


if __name__ == "__main__":
    main()
