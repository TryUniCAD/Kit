"""Check lossless parametric part conversion offline: SLDPRT to Kit JSON and back.

Every generated part is read cold, regenerated, projected to JSON text, and rebuilt from that
text alone. The rebuilt archive must equal the original byte for byte. Each driving dimension is
then edited in JSON and must rebuild, read back, and refuse publication unless that exact result
has a native receipt. One retained sweep pair measures such an edit. SOLIDWORKS is never started.

Usage: CheckPartConversion.py [family ...]; families run in parallel processes.
"""

from collections.abc import Mapping
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
from pathlib import PureWindowsPath
import sys
from zlib import ZLIB_RUNTIME_VERSION

import CheckCircleWriter as circle_check
import CheckEllipseWriter as ellipse_check
from CheckCircleWriter import FORMAT, OPTION, ROOT, demand

from convert import open_document, write_document
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.Commands.Qualified.ExportPartJson import ExportPartJson
from convert.Commands.Qualified.ProjectPartJson import KPartSizes, ProjectPartJson
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.RestorePart import RestorePart
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from interchange.document.Behavior.DocumentIo import ToJson
from tests.Convert.Solidworks.CircleWriting.MakeCircleDoc import MakeCircleDoc
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import KChmfCases, MakeChmfDoc
from tests.Convert.Solidworks.EllipseWriting.MakeEllipseDoc import KEllipseCases, MakeEllipseDoc
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import KShellCases, MakeShellDoc
from tests.Convert.Solidworks.StockCut.MakeCutDoc import KCutCases, MakeCutDoc
from tests.Convert.Solidworks.SweepWriting.MakeSweepDoc import KSweepCases, MakeSweepDoc
from tests.Convert.Solidworks.WidthDepth.MakeEqDoc import KSizedCases, MakeEqDoc

MEASURED = ROOT / "re/solidworks/measurements/2026"
FOLDER = "C:\\KitSdkCandidates\\"
RECEIPTS = {
    "circle": "SdkCircleNative01.json",
    "ellipse": "SdkColdEllipseReceipt01.json",
    "sized": "SdkWidthDepthPreparationNative01.json",
    "cut": "TwoStockColdNative01.json",
    "chamfer": "ChamferDistancePairDisclosedNative01.json",
    "sweep": "SdkStandardSweepReceipt01.json",
    # no shell has a native measurement, so another family's receipt must never publish one
    "shell": "SdkWidthDepthPreparationNative01.json",
}
# retained state must never travel inside the interchange text
HIDDEN = ("solidworks_source_bytes", "record_data", "native_point", "$bytes", "NativeFeature")


def family_cases(family):
    if family == "circle":
        return [(MakeCircleDoc(*row), f"{FOLDER}{row[0]}.SLDPRT", circle_check.EPOCH) for row in circle_check.CASES]
    if family == "ellipse":
        return [(MakeEllipseDoc(slot), *ellipse_check.case_input(slot)[3:]) for slot in range(len(KEllipseCases))]
    if family == "sized":
        return [(MakeEqDoc(*row), f"{FOLDER}{row[0]}.SLDPRT", 1795164000) for row in KSizedCases]
    if family == "cut":
        return [(MakeCutDoc(row), f"{FOLDER}{row.NameValue}.SLDPRT", row.WrittenAt) for row in KCutCases]
    rows, make = {"chamfer": (KChmfCases, MakeChmfDoc), "sweep": (KSweepCases, MakeSweepDoc),
                  "shell": (KShellCases, MakeShellDoc)}[family]
    return [(make(row), rf"{row.FolderValue}\{row.NameValue}.SLDPRT", row.WrittenAt) for row in rows]


def generate(document, locator, epoch, classic=True):
    settings = WriteOptions(values={"final_destination": locator, "solidworks_classic_deflate": classic})
    return PrepareNative(document, BytesIO(), epoch, settings).BytesValue


def read_text(text):
    model = open_document(text.encode(), source_format="interchange.json", strict=True)
    demand(ToJson(model, IndentSize=None) == json.dumps(
        json.loads(text), sort_keys=True, ensure_ascii=False, allow_nan=False), "JSON import changed a field")
    return model


def values_for(receipt, epoch, locator, classic=True):
    return {OPTION: {"written_at": epoch, "receipt": receipt}, "final_destination": locator,
            "solidworks_classic_deflate": classic}


def publish(document, values):
    sink = BytesIO()
    try:
        result = write_document(
            document, sink, destination_format=FORMAT, allow_carrier=False, values=values)
    except ValueError as error:
        demand(not sink.getvalue(), "a refused write left output")
        return None, str(error)
    demand(result.vendor_loadable and result.application_usable and not result.dropped,
           "a measured part lost its measured status")
    return sink.getvalue(), ""


def refused(call, label):
    try:
        call()
    except (ValueError, TypeError) as error:
        return str(error)
    raise AssertionError(f"{label}: unsupported input was accepted")


def edit_sizes(sizes, name, driver):
    """Scale one driver inside the planner limits; circles also prove lengths with many digits."""
    step = 1.0625 if name != "chamfer" else 1.03125
    return {**sizes, driver: sizes[driver] * step if name == "circle" else round(sizes[driver] * step, 4)}


def check_sketch_sizes(model, values, locator, epoch):
    sizes = ReadPartSizes(model)
    for profile in model.sketches:
        for driver in profile.parameter_ids:
            if driver not in sizes:
                continue
            for length in (sizes[driver] * 1.1, round(sizes[driver] * 1.01, 3)):
                wanted = {**sizes, driver: length}
                edited = read_text(ToJson(SetPartSizes(model, wanted)))
                rebuilt = RestorePart(edited, locator, values)
                readback = ProjectPartJson(rebuilt, locator, epoch)
                actual = ReadPartSizes(readback)
                demand(actual[driver] * 0.001 == length * 0.001, "sketch metre word changed")
                demand(generate(rebuilt, locator, epoch) == generate(RestorePart(
                    read_text(ToJson(SetPartSizes(model, actual))), locator, values), locator, epoch),
                    "sketch size changed the regenerated archive")


def check_edits(family, model, receipt, locator, epoch):
    if family in ("circle", "sized"):
        check_sketch_sizes(model, values_for(receipt, epoch, locator), locator, epoch)
    sizes = ReadPartSizes(model)
    owners = {row.id: row for row in model.parameters}
    edits = {}
    for driver in sizes:
        wanted = edit_sizes(sizes, family, driver)
        edited = read_text(ToJson(SetPartSizes(model, wanted)))
        rebuilt = RestorePart(edited, locator, values_for(receipt, epoch, locator))
        again = ReadPartSizes(ProjectPartJson(rebuilt, locator, epoch))
        demand(again == wanted, f"{family}: the edited {driver} read back as {again}")
        demand([(row.id, row.name, row.final_feature_id) for row in ProjectPartJson(rebuilt, locator, epoch).bodies]
               == [(row.id, row.name, row.final_feature_id) for row in model.bodies]
               and len(rebuilt.bodies) == len(model.bodies), f"{family}: an edit changed a body identity")
        payload, reason = publish(rebuilt, values_for(receipt, epoch, locator))
        demand(payload is None, f"{family}: an unmeasured edit was published")
        edits[f"{owners[driver].owner_id}/{owners[driver].name}"] = [sizes[driver], wanted[driver], reason]
    return edits


def check_refusals(family, model, receipt, locator, epoch):
    values = values_for(receipt, epoch, locator)
    sizes = ReadPartSizes(model)
    driver = next(iter(sizes))
    parameters = tuple(replace(row, value=replace(row.value, value=sizes[driver] * 2)) if row.id == driver else row
                       for row in model.parameters)
    sketch = model.sketches[0]
    step = model.feature_timeline[0]
    changes = {
        "extra_metadata": replace(model, metadata={**model.metadata, "extra": True}),
        "forged_source": replace(model, source=replace(model.source, sha256="0" * 64)),
        "renamed_feature": replace(model, feature_timeline=(
            replace(step, name=step.name + " copy"), *model.feature_timeline[1:])),
        "missing_sketch": replace(model, sketches=model.sketches[1:]),
        "extra_attribute": replace(model, sketches=(
            replace(sketch, attributes={**sketch.attributes, "note": 1}), *model.sketches[1:])),
        "forged_sizes": replace(model, metadata={**model.metadata, KPartSizes: {
            **sizes, driver: sizes[driver] * 2}}),
        "missing_sizes": replace(model, metadata={
            key: value for key, value in model.metadata.items() if key != KPartSizes}),
        "missing_receipt": model,
    }
    if step.parameter_ids or sketch.parameter_ids:
        changes["half_edited"] = replace(model, parameters=parameters)
    derived = [row for row in model.parameters if row.expression is not None]
    if derived:
        # both copies of an equation result agree with each other but not with their driver
        stale = replace(derived[0].value, value=derived[0].value.value * 2)
        changes["stale_equation"] = replace(
            model, parameters=tuple(replace(row, value=stale) if row is derived[0] else row
                                    for row in model.parameters),
            feature_timeline=(replace(step, definition=replace(step.definition, length=stale)),))
    return {label: refused(lambda: RestorePart(
        changed, locator, {} if label == "missing_receipt" else values), f"{family} {label}")
        for label, changed in changes.items()}


def check_family(family):
    receipt = json.loads((MEASURED / RECEIPTS[family]).read_bytes())
    rows, models = [], []
    for document, locator, epoch in family_cases(family):
        name = PureWindowsPath(locator).stem
        payload = generate(document, locator, epoch)
        cold = open_document(payload, source_format=FORMAT, strict=True, include_brep=False)
        demand(generate(cold, locator, epoch) == payload, f"{name}: a cold rewrite changed bytes")
        values = values_for(receipt, epoch, locator)
        reason = ""
        try:
            projected, measured = ExportPartJson(cold, values), True
        except ValueError as error:
            projected, measured, reason = ProjectPartJson(cold, locator, epoch), False, str(error)
            demand("no unique exact native measurement" in reason, f"{name}: {reason}")
        demand({(row.id, row.final_feature_id) for row in cold.bodies}
               == {(row.id, row.final_feature_id) for row in projected.bodies}, f"{name}: JSON renamed a body")
        text = ToJson(projected)
        demand(not any(word in text for word in HIDDEN), f"{name}: JSON carries retained native state")
        del cold, projected
        model = read_text(text)
        rebuilt = RestorePart(model, locator, values)
        demand(rebuilt.source.sha256 == sha256(payload).hexdigest()
               and generate(rebuilt, locator, epoch) == payload, f"{name}: JSON rebuilt a different archive")
        output, refusal = publish(rebuilt, values)
        demand((output == payload) if measured else (output is None and bool(refusal)),
               f"{name}: publication disagrees with its measurement")
        rows.append({
            "name": name, "sha256": sha256(payload).hexdigest(), "json_bytes": len(text),
            "native": "measured" if measured else "pending", "json_only_archive_equal": True,
            "features": len(model.feature_timeline), "sketches": len(model.sketches), "bodies": len(model.bodies),
            "edits": check_edits(family, model, receipt, locator, epoch)})
        models.append((model, payload))
    model, _ = models[0]
    _, locator, epoch = family_cases(family)[0]
    report = {"family": family, "cases": rows,
              "refusals": check_refusals(family, model, receipt, locator, epoch)}
    if family == "sweep":
        report["measured_edit"] = check_measured_edit(receipt, models)
    return report


def check_measured_edit(receipt, models):
    """Two retained native sweeps differ only by sizes and file name, so one edit reaches the other."""
    source, _ = models[0]
    target, payload = models[1]
    case = KSweepCases[1]
    locator = rf"{case.FolderValue}\{case.NameValue}.SLDPRT"
    values = values_for(receipt, case.WrittenAt, locator)
    edited = read_text(ToJson(SetPartSizes(source, ReadPartSizes(target))))
    output, reason = publish(RestorePart(edited, locator, values), values)
    demand(output == payload, f"the edited sweep differs from its measured counterpart: {reason}")
    return {"source": KSweepCases[0].NameValue, "result": case.NameValue,
            "sha256": sha256(output).hexdigest(), "sizes": ReadPartSizes(target)}


def guard(event, _):
    if event in {"subprocess.Popen", "os.system", "os.startfile", "winreg.OpenKey"}:
        raise PermissionError(f"offline conversion check attempted {event}")


def run_family(family):
    sys.addaudithook(guard)
    return check_family(family)


if __name__ == "__main__":
    names = sys.argv[1:] or list(RECEIPTS)
    with ProcessPoolExecutor(max_workers=min(7, len(names))) as pool:
        families = list(pool.map(run_family, names))
    print(json.dumps({"schema": "kit.sw2026.part-conversion-offline.v1", "compressor": "classic-level-one",
                      "host_compressor": ZLIB_RUNTIME_VERSION,
                      "families": families}, indent=2,
                     default=lambda value: dict(value) if isinstance(value, Mapping) else str(value)))
