import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import zipfile

parser = argparse.ArgumentParser()
parser.add_argument("--reader-root", type=Path, required=True)
parser.add_argument("--evidence-root", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
if args.output.exists():
    raise ValueError("unused output required")
sys.path.insert(0, str(args.reader_root.resolve() / "src"))
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.Geometry.ReadParaSection import ReadParaSection
from convert.Geometry.Parasolid import ParaHeaderData

truth = json.loads(Path(__file__).parents[1].joinpath("NativeTruth.json").read_bytes())
rows = []
reference = None
for case in truth["cases"]:
    with zipfile.ZipFile(
        args.evidence_root
        / ("Batch" + str(case["batch"]) + "Bundles")
        / case["bundle_sha256"]
    ) as bundle:
        for member in case["archives"]:
            raw = bundle.read(member["file"])
            if sha256(raw).hexdigest() != member["sha256"]:
                raise ValueError("native source hash differs")
            partition = SldprtArchive.from_bytes(raw).require(
                "Contents/Config-0-Partition"
            )
            offset = 0
            bodies = []
            frames = []
            while offset < len(partition):
                section = ReadParaSection(partition, offset + 4, 10000)
                header = ParaHeaderData(section.Data)
                if header is None:
                    raise ValueError("partition frame lacks typed header")
                bodies.append(section.Data[header.body_offset :])
                frames.append(
                    {
                        "start": offset,
                        "end": section.End,
                        "schema": header.schema,
                        "description": header.description,
                        "payload_bytes": len(section.Data),
                    }
                )
                offset = section.End
            if len(bodies) != 2:
                raise ValueError("expected complete partition and delta frames")
            if reference is None:
                reference = bodies
            rows.append(
                {
                    "configuration_sha256": case["configuration_sha256"],
                    "file": member["file"],
                    "source_sha256": member["sha256"],
                    "frames": frames,
                    "part_body_sha256": sha256(bodies[0]).hexdigest(),
                    "delta_body_sha256": sha256(bodies[1]).hexdigest(),
                    "part_diff_offsets": [
                        i
                        for i, (a, b) in enumerate(
                            zip(bodies[0], reference[0], strict=True)
                        )
                        if a != b
                    ],
                    "delta_diff_offsets": [
                        i
                        for i, (a, b) in enumerate(
                            zip(bodies[1], reference[1], strict=True)
                        )
                        if a != b
                    ],
                    "delta_byte_45": bodies[1][45],
                    "byte_45_semantics": "unresolved; not used or relaxed by production repair",
                }
            )
report = {
    "schema": 1,
    "kind": "private native archive saved-state comparison; no source payload publication",
    "tool_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
    "reader_modules": {
        name: sha256((args.reader_root / name).read_bytes()).hexdigest()
        for name in [
            "src/convert/Geometry/ReadParaSection.py",
            "src/convert/Geometry/Parasolid.py",
            "src/convert/adapters/solidworks/Container/Container.py",
        ]
    },
    "files": len(rows),
    "rows": rows,
    "native_calls": 0,
}
args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
print(
    json.dumps(
        {
            "files": len(rows),
            "all_part_bodies_unchanged": all(not r["part_diff_offsets"] for r in rows),
            "delta_diff_domains": sorted(
                {tuple(r["delta_diff_offsets"]) for r in rows}
            ),
            "byte_45_values": sorted({r["delta_byte_45"] for r in rows}),
        }
    )
)
