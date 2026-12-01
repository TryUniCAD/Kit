"""Run strict SDK source reads and negative single-member substitutions offline."""

import argparse
import hashlib
import json
from math import isclose
from pathlib import Path
import sys


SOURCES = {
    "NoOpBefore": "c979ed48249f02a254578bc31ab04365fca5bc61264325af7673406f0b12f246",
    "NoOpAfter": "ed5193322a7166ed8d0cdca9e0fe3abe46233e11c7368f0b42fdabaed60c3269",
    "DepthContrast": "49b9afe5366d6af21dd848f7bcb68cb81d01a6f7f2b2a1dc404778c66db3467e",
    "ProfileContrast": "acedc181f6da5b8d4a0a17521d957b89250e71a1be865533958bd2f5f298195c",
    "CustomText": "fc27be9236f286777726cc2dcc2b38049295b2d52d4375c583ebf3823e49f5f2",
}
P04 = "c1986308375aaf68ebac6f8de61e70a47b9b33535c94271bab2e4bd00504c59d"
PARTITION = "Contents/Config-0-Partition"


def sha(value):
    return hashlib.sha256(value).hexdigest()


def read(path, expected):
    value = path.read_bytes()
    if sha(value) != expected:
        raise ValueError(f"{path.name} does not match the published discovery pin")
    return value


def inspect(value, include_brep=True):
    from convert import open_document

    document = open_document(
        value, source_format="solidworks.sldprt", strict=True, include_brep=include_brep
    )
    body, = document.bodies
    found = body.attributes.get("native_body_atom_id")
    return {
        "sha": sha(value),
        "atom": found,
        "shell_faces_edges_vertices": [
            body.topology.shell_count, body.topology.face_count,
            body.topology.edge_count, body.topology.vertex_count,
        ],
        "volume_mm3": body.topology.volume,
        "closed": [list(ring) for sketch in document.sketches for ring in sketch.closed_profile_entity_ids],
        "parameters_mm": [
            param.value.value for param in document.parameters if param.value.unit == "mm"
        ],
        "spans": [
            [span.stream, span.offset, span.length, span.record_kind]
            for span in (body.provenance.spans if found is not None else ())
        ],
        "linked": bool(document.brep and document.brep.bodies[0].design_body_id == body.id),
        "active_partition_shas": [
            payload.sha256 for payload in document.brep_payloads
            if payload.source_stream == PARTITION and payload.kind == "partition"
        ],
        "diagnostics": [diagnostic.code for diagnostic in document.diagnostics],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True)
    parser.add_argument("--discovery", type=Path, required=True)
    parser.add_argument("--p04", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sdk.resolve() / "src"))
    from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive

    inputs = {
        label: read(args.discovery / label / "Prism.SLDPRT", expected)
        for label, expected in SOURCES.items()
    }
    inputs["P04"] = read(args.p04, P04)
    rows = {name: inspect(value) for name, value in inputs.items()}
    for name in SOURCES:
        row = rows[name]
        if (
            row["atom"] is None or not row["linked"]
            or row["shell_faces_edges_vertices"] != [1, 7, 15, 10]
            or len(row["closed"]) != 1 or len(row["closed"][0]) != 5
            or [span[3] for span in row["spans"]] != ["typed-native-body-atom", "native-body-partition"]
            or not row["active_partition_shas"]
        ):
            raise ValueError(f"disclosed typed ownership failed for {name}")
    discovery = rows["NoOpBefore"]
    if (
        len(discovery["parameters_mm"]) != 1
        or not isclose(discovery["parameters_mm"][0], 13.371, abs_tol=1e-10)
        or round(discovery["volume_mm3"], 7) != 9673.9185
        or rows["DepthContrast"]["parameters_mm"] == discovery["parameters_mm"]
        or rows["ProfileContrast"]["volume_mm3"] == discovery["volume_mm3"]
        or "solidworks.part_text_properties_unavailable" not in rows["CustomText"]["diagnostics"]
        or rows["P04"]["atom"] is not None
        or rows["P04"]["shell_faces_edges_vertices"] != [1, 11, 24, 16]
    ):
        raise ValueError("the discovery and P04 source controls do not match")
    original = inputs["NoOpBefore"]
    original_streams = SldprtArchive.from_bytes(original).streams
    for target in ("DepthContrast", "ProfileContrast", "P04"):
        foreign = SldprtArchive.from_bytes(inputs[target]).require(PARTITION)
        if foreign == original_streams[PARTITION]:
            raise ValueError("the substitution has no scientific contrast")
        expected = {**original_streams, PARTITION: foreign}
        replaced = BuildSldprt(expected, Template=original)
        if SldprtArchive.from_bytes(replaced).streams != expected:
            raise ValueError("partition substitution changed an unrelated member")
        row = inspect(replaced)
        if row["atom"] is not None or row["linked"] or not row["active_partition_shas"]:
            raise ValueError(f"foreign partition unexpectedly attached for {target}")
        rows[f"substitution-{target}"] = row
    summary = inspect(original, include_brep=False)
    if summary["linked"] or summary["atom"] is not None or summary["closed"] != discovery["closed"]:
        raise ValueError("design-only strict SDK read changed contour or attached excluded B-rep")
    rows["DesignOnly"] = summary
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(rows, output, indent=2, sort_keys=True)
        output.write("\n")


if __name__ == "__main__":
    main()
