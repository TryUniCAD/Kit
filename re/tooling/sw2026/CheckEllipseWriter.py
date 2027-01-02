"""Check the full-ellipse blind-boss writer offline against its retained native receipt.

Generates two measured parts and one unmeasured part twice, compares typed streams with
the receipt, reads every parameter back through the strict reader, publishes with the
receipt, and confirms that unsupported input is refused. SOLIDWORKS is never started.
"""

from dataclasses import replace
from io import BytesIO
import json
from math import isclose
from zlib import ZLIB_RUNTIME_VERSION

from CheckCircleWriter import FORMAT, OPTION, demand, digest, refused

from convert import open_document, write_document
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.EllipseWriting.MakeEllipseDoc import KEllipseCases, MakeEllipseDoc, ReadEllipseCase


def case_input(slot):
    """Return the measured row, or the unmeasured part's own destination with no row."""
    receipt, row, streams = ReadEllipseCase(min(slot, 1))
    if slot < 2:
        return receipt, row, streams, row["locator"], row["written_at"]
    return receipt, None, None, row["locator"].replace(KEllipseCases[1][0], KEllipseCases[slot][0]), row["written_at"]


def generate(document, locator, epoch):
    settings = WriteOptions(values={"final_destination": locator})
    first, second = (PrepareNative(document, BytesIO(), epoch, settings).BytesValue for _ in range(2))
    demand(first == second, "two runs produced different bytes")
    return first


def check_model(payload, case):
    name, center, direction, radii, depth = case
    model = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
    sketch, = model.sketches
    curve, = sketch.entities
    driver, = model.parameters
    boss, = (row for row in model.feature_timeline if row.name == "EllipseBoss")
    shape = curve.geometry
    actual = (shape.center.x, shape.center.y, shape.major_axis.x, shape.major_axis.y,
              shape.major_radius, shape.minor_radius, driver.value.value, boss.definition.length.value)
    expected = (*center, *direction, *radii, depth, depth)
    demand(all(isclose(a, b, rel_tol=1e-12) for a, b in zip(actual, expected, strict=True)),
           f"{name}: parameters read back as {actual}, expected {expected}")
    support, = (row for row in model.support_planes if row.id == sketch.support_plane_id)
    demand((str(curve.kind), curve.construction, sketch.name, support.name, driver.name, driver.owner_id,
            driver.value.unit, model.configurations[0].name)
           == ("ellipse", False, "EllipseProfile", "Front Plane", "D1", boss.id, "mm", "Default")
           and sketch.closed_profile_entity_ids == ((curve.id,),) and str(boss.operation) == "create"
           and str(boss.definition.end_condition) == "blind" and not boss.definition.reversed,
           f"{name}: feature semantics changed")
    return {"operation": str(boss.operation)}


def check_graph(payload, case):
    name, center, _, radii, _ = case
    link = ReadNativeLink(SldprtArchive.from_bytes(payload), 0, ReadSource=True)
    demand(link.ResolvedValue.ReportValue.get("completed"), f"{name}: typed stream did not close")
    sketch = next(row.FieldsValue["pd_f80"] for row in link.ResolvedValue.RootsValue
                  if row is not None and row.ClassValue.NameValue == "moProfileFeature_c").FieldsValue
    points = [(row["point"]["pos"]["x"] * 1000, row["point"]["pos"]["y"] * 1000) for row in sketch["points"]]
    demand(len(sketch["ellipses"]) == 1 and all(isclose(a, b, rel_tol=1e-12) for a, b in zip(points[0], center)),
           f"{name}: stored ellipse centre changed")
    spans = sorted({round(((x - center[0]) ** 2 + (y - center[1]) ** 2) ** 0.5, 9) for x, y in points[1:]})
    demand(all(any(isclose(radius, span, rel_tol=1e-9) for span in spans) for radius in radii),
           f"{name}: stored axis points give {spans}")
    return {"points": len(points)}


def check_refusals():
    receipt, _, _, locator, epoch = case_input(0)
    model = MakeEllipseDoc(0)
    sketch, = model.sketches
    curve, = sketch.entities
    boss, = model.feature_timeline
    plane, = model.support_planes
    shape = curve.geometry

    def with_curve(**values):
        return replace(model, sketches=(replace(sketch, entities=(replace(curve, **values),)),))

    variants = {
        "construction_ellipse": with_curve(construction=True),
        "equal_radii": with_curve(geometry=replace(shape, minor_radius=shape.major_radius)),
        "swapped_radii": with_curve(geometry=replace(shape, major_radius=shape.minor_radius, minor_radius=shape.major_radius)),
        "axis_not_unit": with_curve(geometry=replace(shape, major_axis=PlaneVector(2.0, 0.0))),
        "open_profile": replace(model, sketches=(replace(sketch, closed_profile_entity_ids=()),)),
        "second_ellipse": replace(model, sketches=(replace(sketch, entities=(curve, replace(curve, id="entity/other"))),)),
        "reversed_boss": replace(model, feature_timeline=(replace(boss, definition=replace(boss.definition, reversed=True)),)),
        "renamed_support": replace(model, support_planes=(replace(plane, name="Top Plane"),)),
    }
    reasons = {}
    for label, value in variants.items():
        try:
            reasons[label] = refused(lambda: generate(value, locator, epoch))
        except AssertionError as error:
            raise AssertionError(f"{label}: {error}") from error
    sink = BytesIO()

    def publish(document, **values):
        return lambda: write_document(document, sink, destination_format=FORMAT, allow_carrier=False, values=values)

    reasons["missing_receipt"] = refused(publish(model, final_destination=locator), sink)
    changed = {**receipt, "cases": receipt["cases"][:1]}
    reasons["edited_receipt"] = refused(
        publish(model, final_destination=locator, **{OPTION: {"written_at": epoch, "receipt": changed}}), sink)
    _, _, _, pending, epoch = case_input(2)
    reasons["unmeasured_part"] = refused(
        publish(MakeEllipseDoc(2), final_destination=pending, **{OPTION: {"written_at": epoch, "receipt": receipt}}), sink)
    return reasons


def main():
    report = {"schema": "kit.sw2026.ellipse-writer-offline.v1", "compressor": ZLIB_RUNTIME_VERSION, "cases": []}
    for slot, case in enumerate(KEllipseCases):
        receipt, row, measured, locator, epoch = case_input(slot)
        model = MakeEllipseDoc(slot)
        payload = generate(model, locator, epoch)
        complete = open_document(payload, source_format=FORMAT, strict=True)
        demand(complete.brep is not None and not complete.brep_payloads, f"{case[0]}: no derived ellipse body")
        demand(generate(complete, locator, epoch) == payload, f"{case[0]}: default readback changed the archive")
        streams = SldprtArchive.from_bytes(payload).streams
        result = {"name": case[0], "destination": locator, "written_at": epoch, "bytes": len(payload),
                  "sha256": digest(payload), "streams": len(streams),
                  "readback": check_model(payload, case), "typed": check_graph(payload, case), "native": "pending"}
        if row is not None:
            demand({key: digest(value) for key, value in streams.items()} == measured,
                   f"{case[0]}: typed streams differ from the natively measured part")
            exact = digest(payload) == row["archive_sha256"]
            demand(exact or "zlib-ng" in ZLIB_RUNTIME_VERSION, f"{case[0]}: archive differs from the measured part")
            result["native"] = "measured archive" if exact else "measured streams, unmeasured compression"
            if exact:
                for source in (model, complete):
                    sink = BytesIO()
                    outcome = write_document(source, sink, destination_format=FORMAT, allow_carrier=False, values={
                        "final_destination": locator, OPTION: {"written_at": epoch, "receipt": receipt}})
                    demand(sink.getvalue() == payload and outcome.vendor_loadable and outcome.application_usable,
                           f"{case[0]}: receipt did not release the measured archive")
        report["cases"].append(result)
    report["refusals"] = check_refusals()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
