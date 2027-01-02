"""Check the round quarter-arc sweep offline against its native receipt.

Generates two measured parts and two unmeasured parts twice, compares all eleven streams with
the generation record, reads both sketches, every size, the density and the sweep links back,
publishes with the receipt, and confirms that unsupported input is refused. SOLIDWORKS is
never started.
"""

from dataclasses import replace
from io import BytesIO
import json
from math import isclose, pi
from pathlib import Path
from tempfile import TemporaryDirectory
from zlib import ZLIB_RUNTIME_VERSION

from CheckCircleWriter import FORMAT, OPTION, ROOT, demand, digest, refused

from convert import open_document, write_document
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Expression
from tests.Convert.Solidworks.SweepWriting.MakeSweepDoc import KSweepCases, MakeSweepDoc

MEASURED = ROOT / "re/solidworks/measurements/2026"
# these streams hold a compressed kernel body so another zlib changes their bytes
PACKED = {"Contents/Config-0-GhostPartition", "Contents/Config-0-ResolvedFeatures"}


def options(case, **values):
    return {"final_destination": rf"{case.FolderValue}\{case.NameValue}.SLDPRT", **values}


def generate(document, case):
    settings = WriteOptions(values=options(case))
    first, second = (PrepareNative(document, BytesIO(), case.WrittenAt, settings).BytesValue for _ in range(2))
    demand(first == second, f"{case.NameValue}: two runs produced different bytes")
    return first


def near(actual, expected):
    return all(isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(actual, expected, strict=True))


def relations(sketch):
    entity, = sketch.entities
    demand(all(ref.entity_id == entity.id for row in sketch.constraints for ref in row.references),
           f"{sketch.name}: a relation names another entity")
    return sorted((row.kind, tuple(ref.point for ref in row.references)) for row in sketch.constraints)


def check_model(payload, case):
    name = case.NameValue
    model = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
    solid = open_document(payload, source_format=FORMAT)
    demand(model.brep is None and solid.brep is not None and not solid.brep_payloads
           and len(solid.brep.faces) == 3 and model.feature_timeline == solid.feature_timeline
           and model.parameters == solid.parameters, f"{name}: sweep solid and design differ")
    rebuilt = PrepareNative(solid, BytesIO(), case.WrittenAt, WriteOptions(values=options(case)))
    demand(rebuilt.BytesValue == payload, f"{name}: strict readback changed the archive")
    sweep, = (row for row in model.feature_timeline if str(row.kind) == "sweep")
    sketches = {row.id: row for row in model.sketches}
    section, path = sketches[sweep.sketch_id], sketches[sweep.definition.PathSketchId]
    planes = {row.id: row.name for row in model.support_planes}
    demand((section.name, path.name, sweep.name) == case.LabelsValue and str(sweep.operation) == "create"
           and len(sketches) == 2 and [planes[row.support_plane_id] for row in (section, path)]
           == ["Right Plane", "Front Plane"], f"{name}: the sweep or its sketches read back differently")
    circle, arc = (row.entities[0].geometry for row in (section, path))
    radius = case.RadiusValue
    demand(near((circle.center.x, circle.center.y, circle.radius), (0, 0, case.DiameterValue / 2))
           and near((arc.center.x, arc.center.y, arc.radius, arc.start_angle, arc.end_angle),
                    (0, radius, radius, -pi / 2, 0)), f"{name}: the section or path geometry changed")
    demand(relations(section) == [("diameter", ("",)), ("fixed", ("center",))]
           and relations(path) == [("fixed", ("start",)), ("horizontal", ("end", "center")), ("radius", ("",)),
                                   ("vertical", ("center", "start"))],
           f"{name}: sketch relations changed: {relations(section)} {relations(path)}")
    values = {row.id: row for row in model.parameters}
    drivers = [values[key] for row in (section, path) for key in row.parameter_ids]
    twist, = (values[key] for key in sweep.parameter_ids)
    density, = (row for row in values.values() if row.name == "Density")
    body, = model.bodies
    demand(len(values) == 4 and [row.name for row in drivers] == ["D1", "D1"] and density.owner_id == body.id
           and body.final_feature_id == sweep.id and (twist.name, twist.value.value) == ("TwistAngle", 0)
           and near([row.value.value for row in (*drivers, density)],
                    [case.DiameterValue, radius, case.DensityValue]), f"{name}: a size or the density changed")
    return {"section_diameter": case.DiameterValue, "path_radius": radius, "density": case.DensityValue,
            "relations": {row.name: len(row.constraints) for row in (section, path)}}


def check_refusals(receipt):
    case = KSweepCases[0]
    model = MakeSweepDoc(case)
    section, path = model.sketches
    diameter, radius, density = model.parameters
    step, = model.feature_timeline
    front, right = model.support_planes

    def with_arc(**values):
        arc, = path.entities
        return replace(model, sketches=(section, replace(
            path, entities=(replace(arc, geometry=replace(arc.geometry, **values)),))))

    def with_step(**values):
        return replace(model, feature_timeline=(replace(step, **values),))

    circle, = section.entities
    variants = {
        "crossed_owner": with_step(definition=replace(step.definition, PathSketchId=section.id)),
        "swapped_sketches": with_step(sketch_id=path.id, definition=replace(step.definition, PathSketchId=section.id)),
        "half_arc": with_arc(end_angle=pi / 2),
        "moved_arc": with_arc(center=PlaneVector(1.0, case.RadiusValue)),
        "moved_section": replace(model, sketches=(replace(section, entities=(replace(
            circle, geometry=replace(circle.geometry, center=PlaneVector(1.0, 0.0))),)), path)),
        "section_too_large": MakeSweepDoc(case._replace(DiameterValue=60.0)),
        "path_too_large": MakeSweepDoc(case._replace(RadiusValue=151.0)),
        "stale_radius": replace(model, parameters=(
            diameter, replace(radius, value=replace(radius.value, value=30.0)), density)),
        "missing_relation": replace(model, sketches=(section, replace(path, constraints=path.constraints[1:]))),
        "equation": replace(model, parameters=(
            diameter, replace(radius, expression=Expression('"D1@SweepSection" * 3')), density)),
        "no_density": replace(model, parameters=(diameter, radius)),
        "negative_density": MakeSweepDoc(case._replace(DensityValue=-1.0)),
        "crossed_planes": replace(model, support_planes=(replace(front, name=right.name), replace(right, name=front.name))),
        "repeated_name": MakeSweepDoc(case._replace(LabelsValue=("SweepSection", "SweepSection", "Sweep"))),
        "suppressed": with_step(suppressed=True),
        "unknown_metadata": replace(model, metadata={**model.metadata, "extra": True}),
    }
    reasons = {}
    for label, value in variants.items():
        try:
            reasons[label] = refused(lambda: generate(value, case))
        except AssertionError as error:
            raise AssertionError(f"{label}: {error}") from error
    sink = BytesIO()

    def publish(target, **values):
        return lambda: write_document(MakeSweepDoc(target), sink, destination_format=FORMAT, allow_carrier=False,
                                      values=options(target, **values))

    new = KSweepCases[2]
    reasons["missing_receipt"] = refused(publish(case), sink)
    reasons["edited_receipt"] = refused(
        publish(case, **{OPTION: {"written_at": case.WrittenAt, "receipt": {**receipt, "added": 1}}}), sink)
    reasons["unmeasured_part"] = refused(
        publish(new, **{OPTION: {"written_at": new.WrittenAt, "receipt": receipt}}), sink)
    with TemporaryDirectory() as directory:
        target = Path(directory) / f"{case.NameValue}.SLDPRT"
        reasons["file_without_receipt"] = refused(
            lambda: write_document(MakeSweepDoc(case), target, destination_format=FORMAT, allow_carrier=False, values=options(case)))
        demand(not target.exists(), "a refusal created a file")
    return reasons


def main():
    receipt = json.loads((MEASURED / "SdkStandardSweepReceipt01.json").read_bytes())
    plan = json.loads((MEASURED / "SdkStandardSweepStreams01.json").read_bytes())
    report = {"schema": "kit.sw2026.sweep-writer-offline.v1", "compressor": ZLIB_RUNTIME_VERSION, "cases": []}
    for slot, case in enumerate(KSweepCases):
        name = case.NameValue
        model = MakeSweepDoc(case)
        payload = generate(model, case)
        streams = SldprtArchive.from_bytes(payload).streams
        result = {"name": name, "written_at": case.WrittenAt, "bytes": len(payload), "sha256": digest(payload),
                  "streams": len(streams), "readback": check_model(payload, case), "native": "pending"}
        if slot < len(receipt["cases"]):
            expected = plan["candidates"][slot]["streams"]
            changed = {key for key, value in streams.items() if digest(value) != expected[key]}
            exact = digest(payload) == receipt["cases"][slot]["archive_sha256"]
            demand(streams.keys() == expected.keys()
                   and (exact and not changed or "zlib-ng" in ZLIB_RUNTIME_VERSION and changed <= PACKED),
                   f"{name}: streams differ from the natively measured part: {sorted(changed)}")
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
