"""Check the sized-rectangle blind-boss writer offline against its retained native receipt.

Generates two measured parts and two unmeasured parts twice, compares typed streams with
the receipt, reads every size, relation and equation back, publishes with the receipt, and
confirms that unsupported input is refused. SOLIDWORKS is never started.
"""

from dataclasses import replace
from io import BytesIO
import json
from math import isclose
from zlib import ZLIB_RUNTIME_VERSION

from CheckCircleWriter import FORMAT, OPTION, ROOT, demand, digest, refused

from convert import open_document, write_document
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Expression
from tests.Convert.Solidworks.WidthDepth.MakeEqDoc import KSizedCases, MakeEqDoc

EPOCH = 1795164000
MEASURED = ROOT / "re/solidworks/measurements/2026"
ROLES = ("Reference", "Plain")


def options(name, **values):
    return {"final_destination": rf"C:\KitSdkCandidates\{name}.SLDPRT", **values}


def generate(document, name):
    settings = WriteOptions(values=options(name))
    first, second = (PrepareNative(document, BytesIO(), EPOCH, settings).BytesValue for _ in range(2))
    demand(first == second, f"{name}: two runs produced different bytes")
    return first


def check_model(payload, case):
    name, width, height, depth = case
    model = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
    solid = open_document(payload, source_format=FORMAT)
    demand(model.brep is None and solid.brep is not None and len(solid.brep.faces) == 6
           and solid.parameters == model.parameters and solid.selections == model.selections
           and solid.feature_timeline == model.feature_timeline, f"{name}: solid and design differ")
    rebuilt = PrepareNative(solid, BytesIO(), EPOCH, WriteOptions(values=options(name)))
    demand(rebuilt.BytesValue == payload, f"{name}: strict readback changed the archive")
    rows = {row.id: row for row in model.parameters}
    first, second, last = model.parameters
    actual = tuple((row.name, row.value.unit, str(row.role)) for row in (first, second, last))
    demand(actual == (("D1", "mm", "driving"), ("D2", "mm", "driving"),
                      ("D1", "mm", "derived" if depth is None else "driving")),
           f"{name}: size owners changed to {actual}")
    values = tuple(row.value.value for row in (first, second, last))
    demand(all(isclose(a, b, rel_tol=1e-12) for a, b in
               zip(values, (width, height, width / 2 if depth is None else depth), strict=True)),
           f"{name}: sizes read back as {values}")
    boss, = (row for row in model.feature_timeline if row.name == "Boss-Extrude1")
    sketch, = model.sketches
    demand(last.owner_id == boss.id and isclose(boss.definition.length.value, values[2], rel_tol=1e-12)
           and [rows[row.parameter_id].name for row in sketch.constraints if row.parameter_id] == ["D1", "D2"]
           and [str(row.kind) for row in sketch.entities if str(row.kind) != "point"] == ["line"] * 4
           and [len(row) for row in sketch.closed_profile_entity_ids] == [4] and str(boss.operation) == "create"
           and str(boss.definition.end_condition) == "blind" and not boss.definition.reversed,
           f"{name}: feature semantics changed")
    corners = [(row.geometry.start.x, row.geometry.start.y) for row in sketch.entities if str(row.kind) == "line"]
    demand(all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for one, two in
               zip(corners, [(0, 0), (width, 0), (width, height), (0, height)], strict=True) for a, b in zip(one, two)),
           f"{name}: outline read back as {corners}")
    relation = last.expression
    demand(relation is None if depth is not None else
           (relation.source, relation.parameter_ids) == ('"D1@Sketch1" / 2', (first.id,)),
           f"{name}: equation changed")
    return {"equation": None if relation is None else relation.source, "relations": [row.kind for row in sketch.constraints]}


def check_graph(payload, case):
    """Read the corners, axis relations, origin link and equation text with the reader's saved tables."""
    name, width, height, depth = case
    link = ReadNativeLink(SldprtArchive.from_bytes(payload), 0, ReadSource=True)
    demand(link.ResolvedValue.ReportValue.get("completed"), f"{name}: typed stream did not close")
    sketch = next(row.FieldsValue["pd_f80"] for row in link.ResolvedValue.RootsValue
                  if row is not None and row.ClassValue.NameValue == "moProfileFeature_c").FieldsValue
    corners = [(row["point"]["pos"]["x"] * 1000, row["point"]["pos"]["y"] * 1000) for row in sketch["points"]]
    expected = [(0, 0), (width, 0), (width, height), (0, height), (0, 0)]
    demand(len(corners) == 5 and all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for one, two in
                                     zip(corners, expected) for a, b in zip(one, two)), f"{name}: corners changed")
    dims = sketch["dims"]
    axis = [row["d"]["f80"] for row in dims["log_g1"]]
    link_codes = [row["d"]["f80"] for row in dims["log_g2"]]
    demand((axis, link_codes) == ([4, 5, 4, 5], [9]), f"{name}: relations changed to {axis}, {link_codes}")
    manager = link.ConfigValue.RootValue.FieldsValue["f9d0"].FieldsValue
    texts = [row["o"].FieldsValue["f10"] for row in manager["f58"]["items"]]
    demand(texts == (['"D1@Boss-Extrude1" = "D1@Sketch1" / 2'] if depth is None else []),
           f"{name}: stored equations changed to {texts}")
    return {"axis_relations": axis, "origin_relation": link_codes, "equations": texts}


def check_refusals(receipt):
    name = KSizedCases[0][0]
    model = MakeEqDoc(*KSizedCases[0])
    sketch, = model.sketches
    boss, = model.feature_timeline
    plane, = model.support_planes
    height, depth, width = model.parameters

    def with_sketch(**values):
        return replace(model, sketches=(replace(sketch, **values),))

    def with_depth(**values):
        return replace(model, parameters=(height, replace(depth, **values), width))

    moved = replace(sketch.entities[-1], geometry=replace(sketch.entities[-1].geometry, point=PlaneVector(1.0, 0.0)))
    variants = {
        "other_equation": with_depth(expression=Expression('"D1@Sketch1" / 3', (width.id,), "solidworks")),
        "height_equation": with_depth(expression=Expression('"D2@Sketch1" / 2', (height.id,), "solidworks")),
        "missing_origin_link": with_sketch(constraints=sketch.constraints[:-1]),
        "missing_axis_relation": with_sketch(constraints=sketch.constraints[1:]),
        "moved_origin": with_sketch(entities=(*sketch.entities[:-1], moved)),
        "different_width": replace(model, parameters=(height, depth, replace(width, value=replace(width.value, value=40.0)))),
        "reversed_boss": replace(model, feature_timeline=(replace(boss, definition=replace(boss.definition, reversed=True)),)),
        "renamed_support": replace(model, support_planes=(replace(plane, name="Top Plane"),)),
    }
    reasons = {}
    for label, value in variants.items():
        try:
            reasons[label] = refused(lambda: generate(value, name))
        except AssertionError as error:
            raise AssertionError(f"{label}: {error}") from error
    sink = BytesIO()

    def publish(document, target, **values):
        return lambda: write_document(document, sink, destination_format=FORMAT, allow_carrier=False,
                                      values=options(target, **values))

    reasons["missing_receipt"] = refused(publish(model, name), sink)
    reasons["edited_receipt"] = refused(
        publish(model, name, **{OPTION: {"written_at": EPOCH, "receipt": {**receipt, "heldout_inputs_read": 1}}}), sink)
    reasons["unmeasured_part"] = refused(
        publish(MakeEqDoc(*KSizedCases[2]), KSizedCases[2][0],
                **{OPTION: {"written_at": EPOCH, "receipt": receipt}}), sink)
    return reasons


def main():
    receipt = json.loads((MEASURED / "SdkWidthDepthPreparationNative01.json").read_bytes())
    review = json.loads((MEASURED / "SdkWidthDepthReview01.json").read_bytes())["reference"]
    report = {"schema": "kit.sw2026.sized-writer-offline.v1", "compressor": ZLIB_RUNTIME_VERSION, "cases": []}
    for slot, case in enumerate(KSizedCases):
        name = case[0]
        model = MakeEqDoc(*case)
        payload = generate(model, name)
        streams = SldprtArchive.from_bytes(payload).streams
        result = {"name": name, "written_at": EPOCH, "bytes": len(payload), "sha256": digest(payload),
                  "streams": len(streams), "readback": check_model(payload, case),
                  "typed": check_graph(payload, case), "native": "pending"}
        if slot < len(ROLES):
            exact = digest(payload) == receipt["cases"][ROLES[slot]]["generated_sha256"]
            demand(exact or "zlib-ng" in ZLIB_RUNTIME_VERSION, f"{name}: archive differs from the measured part")
            result["native"] = "measured archive" if exact else "unmeasured compression"
            if ROLES[slot] == "Reference":
                demand({key: digest(value) for key, value in streams.items()} == review["stream_sha256"],
                       f"{name}: typed streams differ from the natively measured part")
            if exact:
                sink = BytesIO()
                outcome = write_document(model, sink, destination_format=FORMAT, allow_carrier=False,
                                         values=options(name, **{OPTION: {"written_at": EPOCH, "receipt": receipt}}))
                demand(sink.getvalue() == payload and outcome.vendor_loadable and outcome.application_usable,
                       f"{name}: receipt did not release the measured archive")
        report["cases"].append(result)
    report["refusals"] = check_refusals(receipt)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
