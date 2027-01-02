"""Check the open shell offline against its generation record.

Generates three recorded parts and two new parts twice, compares all ten streams with the
record, reads the block, the wall and the removed cap back, and confirms that publication and
unsupported input are refused. No shell has a native receipt. SOLIDWORKS is never started.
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
from interchange.geometry.Models.Selection import SelectPathElem
from interchange.Records.RecordParameter import Expression
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import KShellCases, MakeLength, MakeShellDoc

RECORD = ROOT / "re/solidworks/measurements/2026/GeneratedOpenShellArchives01.json"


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
    demand(model.brep is None and solid.brep is not None and not solid.brep_payloads
           and len(solid.brep.faces) == 11 and model.feature_timeline == solid.feature_timeline
           and model.parameters == solid.parameters and model.selections == solid.selections,
           f"{name}: shell solid and design differ")
    rebuilt = PrepareNative(solid, BytesIO(), case.WrittenAt, WriteOptions(values=options(case)))
    demand(rebuilt.BytesValue == payload, f"{name}: strict readback changed the archive")
    boss, shell = (row for row in model.feature_timeline if str(row.kind) in ("extrusion", "shell"))
    sketch, = (row for row in model.sketches if row.id == boss.sketch_id)
    plane, = (row for row in model.support_planes if row.id == sketch.support_plane_id)
    left, bottom, right, top = case.CornersValue
    lines = [row.geometry for row in sketch.entities]
    demand((sketch.name, boss.name, shell.name) == case.LabelsValue and plane.name == "Front Plane"
           and str(boss.operation) == "create" and boss.id in shell.input_feature_ids
           and near([value for row in lines for value in (row.start.x, row.start.y)],
                    [left, bottom, right, bottom, right, top, left, top]),
           f"{name}: the block read back differently")
    drivers = [(row.owner_id, row.name, row.value.value) for row in model.parameters if str(row.role) == "driving"]
    demand([row[:2] for row in drivers] == [(boss.id, "D1"), (shell.id, "D1")]
           and near([row[2] for row in drivers], [case.DepthValue, case.WallValue])
           and near([boss.definition.length.value], [case.DepthValue]),
           f"{name}: driving sizes read back differently: {drivers}")
    demand(near([shell.definition.thickness.value], [case.WallValue]) and shell.definition.outward is False,
           f"{name}: the wall changed: {shell.definition}")
    cap, = (row for row in model.selections if row.id in shell.selection_ids)
    demand(len(shell.selection_ids) == 1 and cap.path == (SelectPathElem("feature", boss.id, "face:1"),),
           f"{name}: the removed cap changed: {cap.path}")
    return {"depth": case.DepthValue, "wall": case.WallValue, "removed": cap.path[0].subelement}


def check_refusals():
    case = KShellCases[0]
    model = MakeShellDoc(case)
    boss, shell = model.feature_timeline
    cap, = model.selections
    depth, wall = model.parameters

    def with_shell(**values):
        return replace(model, feature_timeline=(boss, replace(shell, **values)))

    def with_cap(face):
        return replace(model, selections=(replace(cap, path=(SelectPathElem("feature", boss.id, face),)),))

    variants = {
        "outward": with_shell(definition=replace(shell.definition, outward=True)),
        "unknown_side": with_shell(definition=replace(shell.definition, outward=None)),
        "stale_wall": with_shell(definition=replace(shell.definition, thickness=MakeLength(3))),
        "suppressed": with_shell(suppressed=True),
        "wall_fills_width": MakeShellDoc(case._replace(WallValue=20.5)),
        "wall_fills_depth": MakeShellDoc(case._replace(DepthValue=2.8)),
        "zero_wall": MakeShellDoc(case._replace(WallValue=0)),
        "lower_cap": with_cap("face:0"),
        "side_face": with_cap("face:2"),
        "closed_shell": replace(with_shell(selection_ids=()), selections=()),
        "equation": replace(model, parameters=(depth, replace(wall, expression=Expression('"D1@Stock" / 10')))),
    }
    reasons = {}
    for label, value in variants.items():
        try:
            reasons[label] = refused(lambda: generate(value, case))
        except AssertionError as error:
            raise AssertionError(f"{label}: {error}") from error
    sink = BytesIO()

    def publish(**values):
        return lambda: write_document(model, sink, destination_format=FORMAT, allow_carrier=False,
                                      values=options(case, **values))

    reasons["missing_receipt"] = refused(publish(), sink)
    record = json.loads(RECORD.read_bytes())
    reasons["record_is_no_receipt"] = refused(
        publish(**{OPTION: {"written_at": case.WrittenAt, "receipt": record}}), sink)
    with TemporaryDirectory() as directory:
        target = Path(directory) / f"{case.NameValue}.SLDPRT"
        reasons["file_target"] = refused(
            lambda: write_document(model, target, destination_format=FORMAT, allow_carrier=False, values=options(case)))
        demand(not target.exists(), "a refusal created a file")
    return reasons


def main():
    record = json.loads(RECORD.read_bytes())["cases"]
    report = {"schema": "kit.sw2026.shell-writer-offline.v1", "compressor": ZLIB_RUNTIME_VERSION, "cases": []}
    for case in KShellCases:
        name = case.NameValue
        payload = generate(MakeShellDoc(case), case)
        streams = SldprtArchive.from_bytes(payload).streams
        result = {"name": name, "written_at": case.WrittenAt, "bytes": len(payload), "sha256": digest(payload),
                  "streams": len(streams), "readback": check_model(payload, case), "recorded": name in record,
                  "native": "pending"}
        if name in record:
            demand({key: digest(value) for key, value in streams.items()}
                   == {key: value["sha256"] for key, value in record[name]["stream_hashes"].items()},
                   f"{name}: typed streams differ from the generation record")
            demand(digest(payload) == record[name]["hash"] or "zlib-ng" in ZLIB_RUNTIME_VERSION,
                   f"{name}: archive differs from the generation record")
        report["cases"].append(result)
    report["refusals"] = check_refusals()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
