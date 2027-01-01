"""Check the block with one distance chamfer offline against its native receipt.

Generates two measured parts and two unmeasured parts twice, compares all ten streams with
the generation record, reads every size, the edge and the distance face back, publishes with
the receipt, and confirms that unsupported input is refused. SOLIDWORKS is never started.
"""

from dataclasses import replace
from io import BytesIO
import json
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory
from zlib import ZLIB_RUNTIME_VERSION

from CheckCircleWriter import FORMAT, OPTION, ROOT, demand, digest, refused

from convert import open_document, write_document
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Expression
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import KChmfCases, MakeChmfDoc, MakeLength

MEASURED = ROOT / "re/solidworks/measurements/2026"


def options(case, **values):
    return {"final_destination": rf"{case.FolderValue}\{case.NameValue}.SLDPRT", **values}


def generate(document, case):
    settings = WriteOptions(values=options(case))
    first, second = (PrepareNative(document, BytesIO(), case.WrittenAt, settings).BytesValue for _ in range(2))
    demand(first == second, f"{case.NameValue}: two runs produced different bytes")
    return first


def near(actual, expected):
    return all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(actual, expected, strict=True))


def check_model(payload, case):
    name = case.NameValue
    model = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
    solid = open_document(payload, source_format=FORMAT)
    demand(model.brep is None and solid.brep is not None and len(solid.brep.faces) == 7
           and solid.parameters == model.parameters and solid.selections == model.selections
           and solid.feature_timeline == model.feature_timeline, f"{name}: solid and design differ")
    rebuilt = PrepareNative(solid, BytesIO(), case.WrittenAt, WriteOptions(values=options(case)))
    demand(rebuilt.BytesValue == payload, f"{name}: strict readback changed the archive")
    boss, bevel = (row for row in model.feature_timeline if str(row.kind) in ("extrusion", "chamfer"))
    sketch, = (row for row in model.sketches if row.id == boss.sketch_id)
    plane, = (row for row in model.support_planes if row.id == sketch.support_plane_id)
    left, bottom, right, top = case.CornersValue
    lines = [row.geometry for row in sketch.entities]
    demand((sketch.name, boss.name, bevel.name) == case.LabelsValue and plane.name == "Front Plane"
           and str(boss.operation) == "create" and boss.id in bevel.input_feature_ids
           and near([value for row in lines for value in (row.start.x, row.start.y)],
                    [left, bottom, right, bottom, right, top, left, top]),
           f"{name}: the block read back differently")
    drivers = [(row.owner_id, row.name, row.value.value) for row in model.parameters if str(row.role) == "driving"]
    sizes = [case.DepthValue, *case.SetbacksValue]
    demand([row[:2] for row in drivers] == [(boss.id, "D1"), (bevel.id, "D1"), (bevel.id, "D3")][:len(sizes)]
           and near([row[2] for row in drivers], sizes) and near([boss.definition.length.value], sizes[:1]),
           f"{name}: driving sizes read back differently: {drivers}")
    shape = bevel.definition
    distances = [row.value for row in (shape.distance, shape.second_distance) if row is not None]
    demand(near(distances, case.SetbacksValue)
           and shape.mode == ("two_distances" if len(sizes) == 3 else "equal_distance") and shape.angle is None,
           f"{name}: the chamfer mode or distances changed")
    picks = {row.id: row for row in model.selections}
    edge, face = (picks[key] for key in bevel.selection_ids)
    demand([(row.path[0].entity_id, row.path[0].subelement) for row in (edge, face)]
           == [(boss.id, "edge"), (boss.id, "distance face")]
           and all(near((row.point.x, row.point.y, row.point.z), point)
                   for row, point in zip((edge, face), case.PicksValue, strict=True)),
           f"{name}: the edge or distance face changed: {edge.point} {face.point}")
    return {"depth": sizes[0], "distances": distances, "mode": shape.mode, "edge": list(case.PicksValue[0])}


def check_refusals(receipt):
    case = KChmfCases[1]
    model = MakeChmfDoc(case)
    boss, bevel = model.feature_timeline
    edge, face = model.selections
    depth, first, second = model.parameters

    def with_bevel(**values):
        return replace(model, feature_timeline=(boss, replace(bevel, **values)))

    def with_shape(**values):
        return with_bevel(definition=replace(bevel.definition, **values))

    def with_sizes(*sizes):
        return MakeChmfDoc(case._replace(SetbacksValue=sizes))

    def with_picks(*points):
        return replace(model, selections=tuple(
            replace(row, point=SpaceVector(*point)) for row, point in zip((edge, face), points, strict=True)))

    variants = {
        "distance_angle": with_shape(mode="distance_angle"),
        "stale_distance": with_shape(distance=MakeLength(5)),
        "equal_as_two": with_sizes(4, 4),
        "too_wide": with_sizes(4, 70),
        "too_deep": with_sizes(50, 4),
        "suppressed": with_bevel(suppressed=True),
        "no_picks": replace(with_bevel(selection_ids=()), selections=()),
        "corner_pick": with_picks((43.875, 14.625, 18.75), case.PicksValue[1]),
        "face_off_edge": with_picks(case.PicksValue[0], (-21.375, -8.125, 9.375)),
        "edge_outside": with_picks((44, 14.625, 9.375), case.PicksValue[1]),
        "equation": replace(model, parameters=(depth, first, replace(second, expression=Expression('"D1@Bevel" * 2')))),
    }
    reasons = {}
    for label, value in variants.items():
        try:
            reasons[label] = refused(lambda: generate(value, case))
        except AssertionError as error:
            raise AssertionError(f"{label}: {error}") from error
    sink = BytesIO()

    def publish(target, **values):
        return lambda: write_document(MakeChmfDoc(target), sink, destination_format=FORMAT, allow_carrier=False,
                                      values=options(target, **values))

    new = KChmfCases[2]
    reasons["missing_receipt"] = refused(publish(case), sink)
    reasons["edited_receipt"] = refused(
        publish(case, **{OPTION: {"written_at": case.WrittenAt, "receipt": {**receipt, "added": 1}}}), sink)
    reasons["unmeasured_part"] = refused(
        publish(new, **{OPTION: {"written_at": new.WrittenAt, "receipt": receipt}}), sink)
    with TemporaryDirectory() as directory:
        target = Path(directory) / f"{case.NameValue}.SLDPRT"
        reasons["file_without_receipt"] = refused(
            lambda: write_document(MakeChmfDoc(case), target, destination_format=FORMAT, allow_carrier=False, values=options(case)))
        demand(not target.exists(), "a refusal created a file")
    return reasons


def main():
    receipt = json.loads((MEASURED / "ChamferDistancePairDisclosedNative01.json").read_bytes())
    plan = json.loads((MEASURED / "ChamferDistancePairGenerated01.json").read_bytes())
    report = {"schema": "kit.sw2026.chamfer-writer-offline.v1", "compressor": ZLIB_RUNTIME_VERSION, "cases": []}
    for slot, case in enumerate(KChmfCases):
        name = case.NameValue
        model = MakeChmfDoc(case)
        payload = generate(model, case)
        streams = SldprtArchive.from_bytes(payload).streams
        result = {"name": name, "written_at": case.WrittenAt, "bytes": len(payload), "sha256": digest(payload),
                  "streams": len(streams), "readback": check_model(payload, case), "native": "pending"}
        if slot < len(receipt["candidates"]):
            demand({key: digest(value) for key, value in streams.items()} == plan["candidates"][slot]["streams"],
                   f"{name}: typed streams differ from the natively measured part")
            exact = digest(payload) == receipt["candidates"][slot]["candidate_sha256"]
            demand(exact or "zlib-ng" in ZLIB_RUNTIME_VERSION, f"{name}: archive differs from the measured part")
            result["native"] = "measured archive" if exact else "unmeasured compression"
            if exact:
                sink = BytesIO()
                outcome = write_document(
                    model, sink, destination_format=FORMAT, allow_carrier=False,
                    values=options(case, **{OPTION: {"written_at": case.WrittenAt, "receipt": receipt}}))
                demand(sink.getvalue() == payload and outcome.vendor_loadable and outcome.application_usable,
                       f"{name}: receipt did not release the measured archive")
        report["cases"].append(result)
    report["refusals"] = check_refusals(receipt)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
