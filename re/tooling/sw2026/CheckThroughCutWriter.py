"""Check the two-block part with one through-all circular cut offline against its native receipt.

Generates the measured part and two unmeasured parts twice, compares all ten streams with
the receipt, reads every size, plane, relation, end type and cut body back, publishes with
the receipt, and confirms that unsupported input is refused. SOLIDWORKS is never started.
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
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureExtrude import ExtrudeEnd
from interchange.Records.RecordParameter import ParameterValue
from tests.Convert.Solidworks.StockCut.MakeCutDoc import KCutCases, MakeCutDoc

MEASURED = ROOT / "re/solidworks/measurements/2026"


def options(name, **values):
    return {"final_destination": rf"C:\KitSdkCandidates\{name}.SLDPRT", **values}


def generate(document, case):
    settings = WriteOptions(values=options(case.NameValue))
    first, second = (PrepareNative(document, BytesIO(), case.WrittenAt, settings).BytesValue for _ in range(2))
    demand(first == second, f"{case.NameValue}: two runs produced different bytes")
    return first


def near(actual, expected):
    return all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(actual, expected, strict=True))


def check_model(payload, case):
    name = case.NameValue
    model = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
    steps = [row for row in model.feature_timeline if row.operation is not None]
    demand([(row.name, str(row.operation)) for row in steps] ==
           [(case.StocksValue[0].FeatureName, "create"), (case.StocksValue[1].FeatureName, "join"),
            (case.CutNames[1], "cut")], f"{name}: feature order changed")
    planes = {row.id: row.name for row in model.support_planes}
    sketches = {row.id: row for row in model.sketches}
    drivers = {row.owner_id: row for row in model.parameters if row.name == "D1"}
    for step, stock in zip(steps, case.StocksValue):
        left, bottom, right, top = stock.CornersValue
        sketch = sketches[step.sketch_id]
        lines = [row.geometry for row in sketch.entities]
        demand((sketch.name, planes[sketch.support_plane_id]) == (stock.SketchName, stock.PlaneName)
               and len(lines) == 4 and near([value for row in lines for value in (row.start.x, row.start.y)],
                                            [left, bottom, right, bottom, right, top, left, top])
               and [row.kind for row in sketch.constraints][:4] == ["horizontal", "vertical"] * 2
               and near([drivers[step.id].value.value, step.definition.length.value], [stock.DepthValue] * 2)
               and str(step.definition.end_condition) == "blind" and not step.definition.reversed,
               f"{name}: {stock.FeatureName} read back differently")
    cut = steps[2]
    sketch = sketches[cut.sketch_id]
    circle, = (row.geometry for row in sketch.entities)
    demand(near((circle.center.x, circle.center.y, circle.radius), case.CircleValue)
           and (sketch.name, planes[sketch.support_plane_id]) == (case.CutNames[0], case.StocksValue[0].PlaneName)
           and str(cut.definition.end_condition) == "through_all" and cut.definition.length is None
           and not cut.definition.reversed and steps[0].id in cut.input_feature_ids
           and steps[1].id not in cut.input_feature_ids and len(drivers) == 2,
           f"{name}: the cut read back differently")
    return {"depths": [row.value.value for row in drivers.values()], "circle": list(case.CircleValue),
            "planes": [planes[sketches[row.sketch_id].support_plane_id] for row in steps]}


def check_graph(payload, case):
    """Confirm that the stored cut names the first block and its body, and owns no depth."""
    name = case.NameValue
    link = ReadNativeLink(SldprtArchive.from_bytes(payload), 0, ReadSource=True)
    demand(link.ResolvedValue.ReportValue.get("completed"), f"{name}: typed stream did not close")
    nodes = [row for row in link.ResolvedValue.RootsValue
             if row is not None and row.ClassValue.NameValue in ("moExtrusion_c", "moICE_c")]
    demand([row.ClassValue.NameValue for row in nodes] == ["moExtrusion_c", "moICE_c", "moICE_c"],
           f"{name}: native feature classes changed")
    first, _, cut = (row.FieldsValue for row in nodes)
    end = cut["f818"].FieldsValue
    body, = (row["o"].FieldsValue for row in cut["f548"]["items"])
    atom, = (row["o"].FieldsValue for row in first["f528"]["items"])
    demand((end["f0c"], end["f10"], end["f18"]) == (1, 0, None) and body["f108"] == first["f08"]
           and [row["v"] for row in body["refs"]] == [atom["f140"]], f"{name}: the cut selects another body")
    return {"end_type": end["f0c"], "cut_producer": body["f108"], "cut_body": atom["f140"]}


def check_refusals(receipt):
    case = KCutCases[0]
    model = MakeCutDoc(case)
    front, right, cut = model.feature_timeline
    choice, = model.selections
    left, bottom, _, _ = case.StocksValue[0].CornersValue
    twenty = ParameterValue(20, ValueKind.KLength, "mm")

    def with_cut(**values):
        return replace(model, feature_timeline=(front, right, replace(cut, **values)))

    def with_end(**values):
        return with_cut(definition=replace(cut.definition, **values))

    def with_tool(*circle):
        return MakeCutDoc(case._replace(CircleValue=circle))

    moved = case.StocksValue[1]._replace(CornersValue=(-16, -10, -2, 0))
    variants = {
        "blind_cut": with_end(end_condition=ExtrudeEnd.KBlind, length=twenty),
        "through_both": with_end(end_condition="through_all_both"),
        "reversed_cut": with_end(reversed=True),
        "missing_direction": with_end(direction=None),
        "second_block_selected": replace(model, selections=(
            replace(choice, path=(replace(choice.path[0], entity_id=right.id),)),)),
        "no_body_selection": replace(with_cut(selection_ids=()), selections=()),
        "tool_misses_block": with_tool(21, 9, 8),
        "tool_crosses_corner": with_tool(left, bottom, 3),
        "tool_touches_side": with_tool(21, -8, 4),
        "touching_blocks": MakeCutDoc(case._replace(
            StocksValue=(case.StocksValue[0]._replace(CornersValue=(5, -12, 30, -4)), moved))),
        "one_block": replace(model, feature_timeline=(front, cut)),
    }
    reasons = {}
    for label, value in variants.items():
        try:
            reasons[label] = refused(lambda: generate(value, case))
        except AssertionError as error:
            raise AssertionError(f"{label}: {error}") from error
    sink = BytesIO()

    def publish(target, **values):
        return lambda: write_document(MakeCutDoc(target), sink, destination_format=FORMAT, allow_carrier=False,
                                      values=options(target.NameValue, **values))

    reasons["missing_receipt"] = refused(publish(case), sink)
    reasons["edited_receipt"] = refused(
        publish(case, **{OPTION: {"written_at": case.WrittenAt, "receipt": {**receipt, "added": 1}}}), sink)
    reasons["unmeasured_part"] = refused(
        publish(KCutCases[1], **{OPTION: {"written_at": KCutCases[1].WrittenAt, "receipt": receipt}}), sink)
    return reasons


def main():
    receipt = json.loads((MEASURED / "TwoStockColdNative01.json").read_bytes())
    review = json.loads((MEASURED / "SdkMeasuredSelectedStock01.json").read_bytes())["cases"][0]
    report = {"schema": "kit.sw2026.through-cut-writer-offline.v1", "compressor": ZLIB_RUNTIME_VERSION, "cases": []}
    for case in KCutCases:
        name = case.NameValue
        model = MakeCutDoc(case)
        payload = generate(model, case)
        streams = SldprtArchive.from_bytes(payload).streams
        result = {"name": name, "written_at": case.WrittenAt, "bytes": len(payload), "sha256": digest(payload),
                  "streams": len(streams), "readback": check_model(payload, case),
                  "typed": check_graph(payload, case), "native": "pending"}
        if case is KCutCases[0]:
            demand({key: digest(value) for key, value in streams.items()}
                   == {key: row["sha256"] for key, row in review["streams"].items()},
                   f"{name}: typed streams differ from the natively measured part")
            exact = digest(payload) == receipt["plan"]["candidate_sha256"]
            demand(exact or "zlib-ng" in ZLIB_RUNTIME_VERSION, f"{name}: archive differs from the measured part")
            result["native"] = "measured archive" if exact else "unmeasured compression"
            if exact:
                sink = BytesIO()
                outcome = write_document(
                    model, sink, destination_format=FORMAT, allow_carrier=False,
                    values=options(name, **{OPTION: {"written_at": case.WrittenAt, "receipt": receipt}}))
                demand(sink.getvalue() == payload and outcome.vendor_loadable and outcome.application_usable,
                       f"{name}: receipt did not release the measured archive")
        report["cases"].append(result)
    report["refusals"] = check_refusals(receipt)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
