"""Check the circular blind-boss writer offline against its retained native receipt.

Generates two measured parts and three unmeasured parts twice, compares typed streams with
the receipt, reads the result back through the strict reader and the reader's own field
tables, publishes with the receipt, and confirms that unsupported input is refused.
SOLIDWORKS is never started. An unmeasured part stays pending native measurement.
"""

from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
from math import isclose
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zlib import ZLIB_RUNTIME_VERSION

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from convert import open_document, write_document
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from tests.Convert.Solidworks.CircleWriting.MakeCircleDoc import MakeCircleDoc
from tests.Convert.Solidworks.PartConversion.ConicSolids.MakeSolidInput import KCircleCases as CASES

FORMAT = "solidworks.sldprt"
OPTION = "solidworks_native_measurement"
EPOCH = 1794974400
RECEIPT = ROOT / "re/solidworks/measurements/2026/SdkCircleNative01.json"
RECEIPT_SHA = "bc49ba2f4fd8215f2772c16dc7bdfc7c973f2dcacc4214b4890ef2bdb8ad6be0"


def demand(condition, message):
    if not condition:
        raise AssertionError(message)


def digest(value):
    return sha256(value).hexdigest()


def options(name, **values):
    return {"final_destination": rf"C:\KitSdkCandidates\{name}.SLDPRT", **values}


def generate(document, name):
    settings = WriteOptions(values=options(name))
    first, second = (PrepareNative(document, BytesIO(), EPOCH, settings).BytesValue for _ in range(2))
    demand(first == second, f"{name}: two runs produced different bytes")
    return first


def check_model(payload, case):
    """Compare every authored parameter with the strict public reader."""
    name, center, driver, depth, is_diameter, is_reversed = case
    model = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
    sketch, = model.sketches
    circle, = sketch.entities
    radial, = (row for row in sketch.constraints if row.kind in ("radius", "diameter"))
    boss, = (row for row in model.feature_timeline if row.name == "Boss-Extrude1")
    profile, = (row for row in model.feature_timeline if row.name == "Sketch1")
    values = {row.id: row for row in model.parameters}
    demand(len(values) == 2, f"{name}: unexpected parameter count")
    drive, length = values[radial.parameter_id], values[boss.parameter_ids[0]]
    demand((drive.name, drive.owner_id, drive.value.unit, length.name, length.owner_id, length.value.unit)
           == ("D1", profile.id, "mm", "D1", boss.id, "mm"), f"{name}: driver ownership changed")
    actual = (circle.geometry.center.x, circle.geometry.center.y, circle.geometry.radius,
              drive.value.value, length.value.value, boss.definition.length.value)
    expected = (*center, driver / 2 if is_diameter else driver, driver, depth, depth)
    demand(all(isclose(a, b, rel_tol=1e-12) for a, b in zip(actual, expected, strict=True)),
           f"{name}: parameters read back as {actual}, expected {expected}")
    demand(str(circle.kind) == "circle" and not circle.construction
           and sketch.closed_profile_entity_ids == ((circle.id,),)
           and str(boss.definition.end_condition) == "blind" and boss.definition.reversed is is_reversed
           and radial.driving, f"{name}: feature semantics changed")
    support, = (row for row in model.support_planes if row.id == sketch.support_plane_id)
    demand(support.name == ("Top Plane" if is_reversed else "Front Plane") and model.configurations[0].name == "modeled default",
           f"{name}: support or configuration changed")
    fixed, = (row for row in sketch.constraints if row.kind == "fixed")
    demand(str(boss.operation) == "create" and [(row.entity_id, row.point) for row in fixed.references]
           == [(circle.id, "center")], f"{name}: first body or centre relation changed")
    again = PrepareNative(model, BytesIO(), EPOCH, WriteOptions(values=options(name))).BytesValue
    demand(again == payload, f"{name}: the part that was read back is written differently")
    complete = open_document(payload, source_format=FORMAT, strict=True)
    demand(complete.brep is not None and not complete.brep_payloads, f"{name}: no derived circle body")
    demand(generate(complete, name) == payload, f"{name}: default readback changed the archive")
    return {"driver": radial.kind, "rewritten_after_read": True, "default_strict_read": "solid"}


def check_graph(payload, case):
    """Read the stored records with the reader's saved tables."""
    name, center, driver, _, is_diameter, _ = case
    link = ReadNativeLink(SldprtArchive.from_bytes(payload), 0, ReadSource=True)
    demand(link.ResolvedValue.ReportValue.get("completed"), f"{name}: typed stream did not close")
    sketch = next(row.FieldsValue["pd_f80"] for row in link.ResolvedValue.RootsValue
                  if row is not None and row.ClassValue.NameValue == "moProfileFeature_c").FieldsValue
    dims = sketch["dims"]
    fixed, = dims["log_g1"]
    radial, = dims["val_g1"]
    value = radial["d"].FieldsValue
    center_point = sketch["points"][0]["point"]["pos"]
    demand((sketch["narcs"], sketch["npoints"], sketch["nlines"]) == (1, 2, 0), f"{name}: sketch counts changed")
    demand(all(isclose(a, b * 0.001, rel_tol=1e-12) for a, b in zip((center_point["x"], center_point["y"]), center)),
           f"{name}: stored centre changed")
    demand(isclose(value["f28"].FieldsValue["f58"], driver * 0.001, rel_tol=1e-12)
           and value["f80"] == (15 if is_diameter else 3), f"{name}: stored radial driver changed")
    demand(fixed["d"]["f80"] == 17 and fixed["d"]["h1"].FieldsValue["idx"] == 0, f"{name}: centre relation changed")
    return {"fixed_relation_code": fixed["d"]["f80"], "radial_code": value["f80"]}


def refused(action, sink=None):
    try:
        action()
    except (TypeError, ValueError) as error:
        demand(sink is None or not sink.getvalue(), "a refusal wrote bytes")
        return str(error)
    raise AssertionError("unsupported input was accepted")


def check_refusals(receipt):
    case = CASES[1]
    name = case[0]
    model = MakeCircleDoc(*case)
    sketch, = model.sketches
    entity, = sketch.entities
    boss, = model.feature_timeline
    plane, = model.support_planes
    variants = {
        "missing_fixed_center": replace(model, sketches=(replace(sketch, constraints=sketch.constraints[1:]),)),
        "missing_driver": replace(model, sketches=(replace(sketch, constraints=sketch.constraints[:1]),)),
        "construction_circle": replace(model, sketches=(replace(sketch, entities=(replace(entity, construction=True),)),)),
        "open_profile": replace(model, sketches=(replace(sketch, closed_profile_entity_ids=()),)),
        "second_circle": replace(model, sketches=(replace(sketch, entities=(entity, replace(entity, id="circle/other"))),)),
        "different_radius": replace(model, sketches=(replace(sketch, entities=(
            replace(entity, geometry=replace(entity.geometry, radius=9.0)),)),)),
        "reversed_boss": replace(model, feature_timeline=(replace(boss, definition=replace(boss.definition, reversed=True)),)),
        "renamed_support": replace(model, support_planes=(replace(plane, name="Top Plane"),)),
    }
    reasons = {label: refused(lambda: generate(value, name)) for label, value in variants.items()}
    sink = BytesIO()
    values = options(name)
    reasons["missing_receipt"] = refused(
        lambda: write_document(model, sink, destination_format=FORMAT, allow_carrier=False, values=values), sink)
    pending = CASES[2]
    measured = options(pending[0], **{OPTION: {"written_at": EPOCH, "receipt": receipt}})
    reasons["unmeasured_part"] = refused(
        lambda: write_document(MakeCircleDoc(*pending), sink, destination_format=FORMAT,
                               allow_carrier=False, values=measured), sink)
    with TemporaryDirectory() as directory:
        target = Path(directory) / f"{name}.SLDPRT"
        target.write_bytes(b"keep")
        reasons["existing_file"] = refused(
            lambda: write_document(model, target, destination_format=FORMAT, allow_carrier=False, overwrite=True))
        demand(target.read_bytes() == b"keep" and len(list(target.parent.iterdir())) == 1,
               "a refusal changed the destination")
    return reasons


def check_publication(model, name, payload, receipt):
    """Release the measured archive from the authored model and from the part that was read back."""
    sink = BytesIO()
    values = options(name, **{OPTION: {"written_at": EPOCH, "receipt": receipt}})
    result = write_document(model, sink, destination_format=FORMAT, allow_carrier=False, values=values)
    demand(sink.getvalue() == payload and result.vendor_loadable and result.application_usable,
           f"{name}: receipt did not release the measured archive")


def main():
    data = RECEIPT.read_bytes()
    demand(digest(data) == RECEIPT_SHA, "native receipt changed")
    receipt = json.loads(data)
    rows = {row["name"]: row for row in receipt["cases"]}
    report = {"schema": "kit.sw2026.circle-writer-offline.v1", "compressor": ZLIB_RUNTIME_VERSION, "cases": []}
    for case in CASES:
        name = case[0]
        model = MakeCircleDoc(*case)
        payload = generate(model, name)
        streams = SldprtArchive.from_bytes(payload).streams
        row = rows.get(name)
        result = {"name": name, "bytes": len(payload), "sha256": digest(payload), "streams": len(streams),
                  "readback": check_model(payload, case), "typed": check_graph(payload, case)}
        if row is None:
            result["native"] = "pending"
        else:
            demand({key: (len(value), digest(value)) for key, value in streams.items()}
                   == {key: (value["bytes"], value["sha256"]) for key, value in row["streams"].items()},
                   f"{name}: typed streams differ from the natively measured part")
            exact = digest(payload) == row["candidate_sha256"]
            demand(exact or "zlib-ng" in ZLIB_RUNTIME_VERSION, f"{name}: archive differs from the measured part")
            result["native"] = "measured archive" if exact else "measured streams, unmeasured compression"
            if exact:
                check_publication(model, name, payload, receipt)
                check_publication(open_document(payload, source_format=FORMAT, strict=True, include_brep=False),
                                  name, payload, receipt)
                check_publication(open_document(payload, source_format=FORMAT, strict=True), name, payload, receipt)
        report["cases"].append(result)
    report["refusals"] = check_refusals(receipt)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
