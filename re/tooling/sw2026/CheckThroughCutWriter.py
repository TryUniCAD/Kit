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
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Core.Adapter import NativePartModel, ReadNativePart, SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.ReadStockScope import ReadStockScope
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
    solid = open_document(payload, source_format=FORMAT)
    demand(model.brep is None and solid.brep is not None and not solid.brep_payloads
           and len(solid.brep.bodies) == len(solid.bodies) == 2 and model.feature_timeline == solid.feature_timeline
           and model.parameters == solid.parameters and model.selections == solid.selections,
           f"{name}: stock solids and design differ")
    rebuilt = PrepareNative(solid, BytesIO(), case.WrittenAt, WriteOptions(values=options(name)))
    demand(rebuilt.BytesValue == payload, f"{name}: strict readback changed the archive")
    steps = [row for row in model.feature_timeline if row.operation is not None]
    demand([(row.name, str(row.operation)) for row in steps] ==
           [(case.StocksValue[0].FeatureName, "create"), (case.StocksValue[1].FeatureName, "create"),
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
           and steps[1].id not in cut.input_feature_ids and len(drivers) == 2
           and steps[0].id not in steps[1].input_feature_ids and not sketch.constraints,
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


def boxes(model):
    return {row.id: [*(getattr(row.topology.bounding_box.minimum, axis) for axis in "xyz"),
                     *(getattr(row.topology.bounding_box.maximum, axis) for axis in "xyz")] for row in model.bodies}


def check_bodies(payload, case, native=None):
    """Confirm both public bodies against the stored atoms and, when measured, the native boxes."""
    name = case.NameValue
    model = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
    link = ReadNativeLink(SldprtArchive.from_bytes(payload), 0, ReadSource=True)
    atoms = [row["o"].FieldsValue for row in link.ConfigValue.RootValue.FieldsValue["fd88"]["atoms"]]
    steps = [row for row in model.feature_timeline if row.operation is not None]
    drilled, loose, cut = steps
    demand([row["f130"] for row in atoms] == [row.attributes["native_object_id"] for row in (drilled, loose)],
           f"{name}: the stored atoms have other producers")
    demand([(row.id, row.name, row.final_feature_id, row.attributes["native_body_atom_id"]) for row in model.bodies]
           == [(f"sldprt:body:{atom['f140']}", step.name, step.id, atom["f140"])
               for atom, step in zip(atoms, (cut, loose), strict=True)], f"{name}: a body has another identity")
    pick, = (row for row in model.selections if row.id in cut.selection_ids)
    demand([(row.entity_kind, row.entity_id, row.subelement) for row in pick.path] == [("feature", drilled.id, "body")],
           f"{name}: the cut picks another body")
    spans = [row.provenance.spans[0] for row in (*model.bodies, pick)]
    demand(len({(row.stream, row.offset) for row in spans}) == 3, f"{name}: two records share one source object")
    found = boxes(model)
    if native:
        for body, stock in zip(model.bodies, case.StocksValue, strict=True):
            demand(all(isclose(a, b, abs_tol=1e-9) for a, b in
                       zip(found[body.id], native[stock.FeatureName]["box_mm"], strict=True)),
                   f"{name}: {body.id} has another box than SOLIDWORKS measured")
    return {"boxes_mm": found, "native_boxes": "equal" if native else "pending"}


def check_body_refusals(payload):
    """Confirm that unproven records keep the single fallback body instead of inventing two."""
    archive = SldprtArchive.from_bytes(payload)
    model = NativePartModel(archive, None)
    first, second, cut = model.operations
    scope = model.StockBodies
    drawn = model.sketches[2]

    def tool(*circle):
        profiles = tuple(replace(row, coordinates=circle) for row in drawn.profiles) if circle else ()
        return replace(model, sketches=(*model.sketches[:2], replace(
            drawn, profiles=profiles, markers=drawn.markers if circle else ())))

    def count(value):
        return len(ReadNativePart(SldprtAdapter(), archive, payload, "", ReadOptions(include_brep=False),
                                  ModelValue=value).bodies)

    demand(count(model) == 2, "the control part lost a body")
    cases = {
        "other_stock_picked": replace(model, StockBodies=replace(scope, PickedId=second.object_id)),
        "no_scope": replace(model, StockBodies=None),
        "no_tool": tool(),
        "tool_misses_block": tool(21.0, 9.0, 8.0),
        "tool_crosses_corner": tool(12.0, -12.0, 3.0),
        "tool_divides_block": tool(21.0, -8.0, 4.5),
        "touching_stocks": replace(model, sketches=(model.sketches[0], replace(
            model.sketches[0], object_id=model.sketches[1].object_id, name=model.sketches[1].name), model.sketches[2])),
    }
    results = {label: count(value) for label, value in cases.items()}

    def scoped(change):
        link = ReadNativeLink(SldprtArchive.from_bytes(payload), 0, ReadSource=True)
        nodes = IndexFeatures(link)
        change(link.ConfigValue.RootValue.FieldsValue["fd88"], *(
            nodes[row.object_id].FieldsValue for row in (first, second, cut)))
        return ReadStockScope(model, link, nodes)

    def body(fields):
        return fields["f548"]["items"][0]["o"].FieldsValue

    demand(scoped(lambda *_: None) == scope, "the control scope changed")
    def atom(fields):
        return fields["f528"]["items"][0]["o"].FieldsValue

    tampered = {
        "conflicting_stock_reference": lambda _, one, two, __: two.update(f538=one["f528"]["items"][0]["o"]),
        "first_other_owner": lambda _, one, two, __: atom(one).update(f12c=two["f08"]),
        "second_other_owner": lambda _, one, two, __: atom(two).update(f12c=one["f08"]),
        "first_non_solid": lambda _, one, *__: atom(one).update(body_kind=1),
        "second_non_solid": lambda _, one, two, __: atom(two).update(body_kind=1),
        "unlisted_atom": lambda manager, *_: manager.update(atoms=manager["atoms"][:1]),
        "swapped_atoms": lambda manager, *_: manager.update(atoms=manager["atoms"][::-1]),
        "shared_atom": lambda _, one, two, __: two.update(f528=one["f528"], f498=one["f498"]),
        "other_result_number": lambda _, one, *__: one.update(f498=[{"v": 999}]),
        "pick_names_other_atom": lambda *rows: body(rows[3]).update(refs=[{"v": 102}]),
        "pick_names_other_feature": lambda *rows: body(rows[3]).update(f108=second.object_id),
        "automatic_scope": lambda *rows: rows[3].update(f544=0),
    }
    results.update({label: 1 if scoped(change) is None else 2 for label, change in tampered.items()})
    demand(set(results.values()) == {1}, f"an unproven record produced two bodies: {results}")
    return results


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
                  "typed": check_graph(payload, case), "bodies": check_bodies(
                      payload, case, receipt["snapshots"]["initial"]["bodies"] if case is KCutCases[0] else None),
                  "native": "pending"}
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
    measured = KCutCases[0]
    longer = measured._replace(StocksValue=(
        measured.StocksValue[0], measured.StocksValue[1]._replace(DepthValue=29)))
    report["edited_bodies"] = check_bodies(
        generate(MakeCutDoc(longer), longer), longer, receipt["snapshots"]["edited"]["bodies"])
    report["one_body_fallbacks"] = check_body_refusals(generate(MakeCutDoc(measured), measured))
    report["refusals"] = check_refusals(receipt)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
