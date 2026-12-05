import hashlib
import json
from math import pi
import os
from pathlib import Path
import runpy
import sys
import time
import traceback

root = Path(r"C:\Users\jdhar\.kit\campaigns\CadCampaign20261204\IntegratedSource-57e6d88b")
pins = {
    "re/automation/PairedCaptures/FusionCapture.py": "afb47d9939aad5892c770ba127e50633cc78349a815849121a8ae66533a3771e",
    "re/automation/PairedCaptures/FusionBindings.py": "bac7b4426fba087cce738e816871b9419c4adecad6c88c9470d9a6d4b0f3e3d9",
    "re/automation/PairedCaptures/FusionFreshProcess.py": "4238a34afd4812a708281fd6865d62d24bc0a3a357595aeeee1eda3feaedcc87",
}
for relative, expected in pins.items():
    path = root / relative
    if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("frozen attribute capture dependency changed: " + relative)
sys.path.insert(0, str(root / "re/automation"))
helper = runpy.run_path(str(root / "re/automation/PairedCaptures/FusionCapture.py"))
bindings = runpy.run_path(str(root / "re/automation/PairedCaptures/FusionBindings.py"))
helper["capture_sketch_bindings"] = bindings["capture_sketch_bindings"]
fresh = runpy.run_path(str(root / "re/automation/PairedCaptures/FusionFreshProcess.py"))
from CaptureTools.Catalogue.Fusion.VerifyReport import VerifyControls

control = root / "re/Fusion/Study/thinextrudes-c1632bcb5efe/ordinary_rectangle_control.f3d"
control_pin = {"path": control.relative_to(root).as_posix(), "sha256": hashlib.sha256(control.read_bytes()).hexdigest(), "size_bytes": control.stat().st_size}
owned = []
report = {"scope": "CadCampaign20261204-api-attribute-discovery", "source_revision": "57e6d88bf245d9a201e895fd7aea25e36fca307a", "pins": {"control": control_pin, **pins}, "application_build": app.version, "process_id": os.getpid(), "started_unix_seconds": time.time(), "cases": [], "errors": []}


def attribute_rows(owner):
    rows = []
    for index in range(owner.attributes.count):
        attribute = owner.attributes.item(index)
        rows.append({"group": attribute.groupName, "name": attribute.name, "value": attribute.value, "parent_object_type": attribute.parent.objectType})
    return sorted(rows, key=lambda row: (row["group"], row["name"], row["value"]))


def entity_dump(label):
    raw = app.executeTextCommand("PAsset.EntityIds")
    (work / (label + ".EntityIds.json")).write_text(raw, encoding="utf-8")
    entities = json.loads(raw)
    rows = []
    for entity in entities:
        if entity.get("entityId", -1) >= 0:
            try:
                text = app.executeTextCommand("PEntity.Properties " + str(entity["entityId"]))
                rows.append({"identity": entity, "raw": text, "properties": json.loads(text)})
            except Exception:
                rows.append({"identity": entity, "raw": locals().get("text"), "error": traceback.format_exc()})
    (work / (label + ".EntityProperties.json")).write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


cases = [
    ("00-empty", "document", [], False),
    ("01-ascii", "document", [("KitAttrProbe", "First", "alpha-17")], False),
    ("02-unicode", "document", [("KitAttrProbe", "First", "alpha-17"), ("KitAttrProbe", "First", "é漢字\nline-two")], False),
    ("03-empty-value", "document", [("KitAttrProbe", "First", "")], False),
    ("04-two-names", "document", [("KitAttrProbe", "First", "alpha-17"), ("KitAttrProbe", "SecondLonger", "beta-29")], False),
    ("05-two-groups", "document", [("KitAttrProbe", "First", "alpha-17"), ("OtherProbe", "First", "beta-29")], False),
    ("06-delete", "document", [("KitAttrProbe", "First", "alpha-17"), ("KitAttrProbe", "SecondLonger", "beta-29")], True),
    ("07-component", "component", [("KitAttrProbe", "First", "alpha-17")], False),
    ("08-body", "body", [("KitAttrProbe", "First", "alpha-17")], False),
    ("09-feature", "feature", [("KitAttrProbe", "First", "alpha-17")], False),
]
case_mode = globals().get("ATTRIBUTE_CASE_MODE", "discovery")
if case_mode not in ("discovery", "mixed", "holdout"):
    raise ValueError("unsupported attribute corpus split")
if case_mode == "mixed":
    cases = [
        ("10-mixed-owners", "document", [("SharedGroup", "Shared", "document-17"), ("SharedGroup", "Second", "document-29")], False),
        ("11-mixed-delete-all", "document", [("SharedGroup", "Shared", "document-17"), ("SharedGroup", "Second", "document-29")], False),
    ]
if case_mode == "holdout":
    cases = [
        ("12-independent-unicode", "document", [("Réserve漢", "LongName-2039", "reserved-\U00010437\nλ"), ("OtherReserve", "LongName-2039", "x" * 257)], False),
        ("13-independent-repeated-key", "document", [("SharedGroup", "Shared", "independent-document-43"), ("SharedGroup", "Distinct", "independent-document-71")], False),
    ]
report["scope"] = "CadCampaign20261204-api-attribute-" + case_mode
try:
    if app.documents.count != 0:
        raise RuntimeError("attribute corpus requires an empty owned Fusion process")
    fresh["measure_control"](helper, app, control_pin, owned, report, "healthy_control_before")
    for label, owner_kind, attributes, delete_first in cases:
        row = {"id": label, "split": "holdout" if case_mode == "holdout" else "discovery", "owner": owner_kind, "requested_attributes": attributes, "delete_first": delete_first, "api_calls": [{"call": "FusionCapture.build_circle_sketch+extrude" if case_mode == "holdout" else "FusionCapture.build_boss", "arguments": {"basis": "YZ", "diameter_mm": 17, "depth_mm": 13} if case_mode == "holdout" else {"basis": "XY", "direction": 1}, "source_sha256": pins["re/automation/PairedCaptures/FusionCapture.py"]}]}
        report["cases"].append(row)
        try:
            if case_mode == "holdout":
                document = helper["build_circle_sketch"](app, {"basis": "YZ"})
                design = helper["design_of"](document)
                component = design.rootComponent
                design.allParameters.itemByName("diameter_mm").expression = "17 mm"
                feature = helper["extrude"](component, component.sketches.item(0).profiles.item(0), "depth_mm", "13 mm", helper["adsk"].fusion.FeatureOperations.NewBodyFeatureOperation, 1)
            else:
                document, design, component, feature = helper["build_boss"](app, {"basis": "XY", "direction": 1})
            owned.append(document)
            owners = {"document": document, "component": component, "body": component.bRepBodies.item(0), "feature": feature}
            owner = owners[owner_kind]
            row["owner_object_type"] = owner.objectType
            if hasattr(owner, "entityToken"):
                row["owner_entity_token"] = owner.entityToken
            for group, name, value in attributes:
                row["api_calls"].append({"call": owner.objectType + ".attributes.add", "arguments": [group, name, value]})
                if owner.attributes.add(group, name, value) is None:
                    raise RuntimeError("attribute creation returned null")
            if delete_first:
                row["api_calls"].append({"call": "Attribute.deleteMe", "arguments": ["KitAttrProbe", "First"]})
                if not owner.attributes.itemByName("KitAttrProbe", "First").deleteMe():
                    raise RuntimeError("attribute deletion failed")
            if case_mode != "discovery":
                for kind in ("component", "body", "feature"):
                    for name, value in (("Shared", kind + "-31"), ("Second", kind + "-53")):
                        row["api_calls"].append({"call": owners[kind].objectType + ".attributes.add", "arguments": ["SharedGroup", name, value]})
                        if owners[kind].attributes.add("SharedGroup", name, value) is None:
                            raise RuntimeError("mixed owner attribute creation failed")
                if label == "11-mixed-delete-all":
                    for kind, target in owners.items():
                        for attribute in [target.attributes.item(index) for index in range(target.attributes.count)]:
                            row["api_calls"].append({"call": "Attribute.deleteMe", "owner": kind, "arguments": [attribute.groupName, attribute.name]})
                            if not attribute.deleteMe():
                                raise RuntimeError("mixed owner attribute deletion failed")
                row["additional_owner_attributes_authored"] = {kind: attribute_rows(owners[kind]) for kind in ("component", "body", "feature")}
            row["attributes_authored"] = attribute_rows(owner)
            if design.computeAll() is not True:
                raise RuntimeError("attribute seed did not rebuild")
            row["authored"] = helper["measure"](document, label + "-authored")
            schema = work / (label + ".Schema.xml")
            row["schema_result"] = app.executeTextCommand('Document.DumpAcitveDocSchema "' + str(schema) + '"')
            if not schema.is_file():
                raise RuntimeError("active document schema command did not produce its file")
            row["schema_sha256"] = hashlib.sha256(schema.read_bytes()).hexdigest()
            entity_dump(label)
            row["archive"] = fresh["save_archive"](helper, document, work, label + ".f3d")
            helper["close"](document, owned)
            document = helper["reopen"](app, work / row["archive"]["file"], owned)
            design = helper["design_of"](document)
            component = design.rootComponent
            feature = component.features.extrudeFeatures.item(0)
            owners = {"document": document, "component": component, "body": component.bRepBodies.item(0), "feature": feature}
            owner = owners[owner_kind]
            row["attributes_reopened"] = attribute_rows(owner)
            if row["attributes_reopened"] != row["attributes_authored"]:
                raise RuntimeError("attribute save/reopen changed the exact semantic values")
            if case_mode != "discovery":
                row["additional_owner_attributes_reopened"] = {kind: attribute_rows(owners[kind]) for kind in ("component", "body", "feature")}
                if row["additional_owner_attributes_reopened"] != row["additional_owner_attributes_authored"]:
                    raise RuntimeError("mixed owner attributes changed on reopen")
            if design.computeAll() is not True:
                raise RuntimeError("reopened attribute seed did not rebuild")
            row["reopened"] = helper["measure"](document, label + "-reopened")
            for measured in (row["authored"], row["reopened"]):
                expected_volume = pi * 8.5**2 * 13 if case_mode == "holdout" else 8000
                expected_center = [6.5, 0, 0] if case_mode == "holdout" else [20, 10, 5]
                if measured["body_count"] != 1 or abs(measured["volume_mm3"] - expected_volume) > 1e-5 or any(abs(actual - expected) > 1e-6 for actual, expected in zip(measured["center_of_mass_mm"], expected_center, strict=True)):
                    raise RuntimeError("attribute seed changed its independently known geometry")
            row["status"] = "completed"
        except Exception:
            row["status"] = "failed"
            row["diagnostic"] = traceback.format_exc()
            report["errors"].append(label)
        finally:
            for document in list(owned):
                helper["close"](document, owned)
            (work / "AttributeCorpusReport.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    fresh["measure_control"](helper, app, control_pin, owned, report, "healthy_control_after")
    VerifyControls(report)
except Exception:
    report["errors"].append(traceback.format_exc())
finally:
    for document in list(owned):
        helper["close"](document, owned)
    if app.documents.count != 0:
        report["errors"].append("owned Fusion process retained documents")
    report["ended_unix_seconds"] = time.time()
    report["status"] = "failed" if report["errors"] else "completed"
    (work / "AttributeCorpusReport.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
result = {"status": report["status"], "case_count": len(report["cases"]), "completed": sum(row.get("status") == "completed" for row in report["cases"]), "errors": report["errors"], "report_sha256": hashlib.sha256((work / "AttributeCorpusReport.json").read_bytes()).hexdigest(), "decode_qualified": False}
