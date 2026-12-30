from pathlib import Path
import hashlib, json, time, math
import pythoncom
from win32com.client import VARIANT

checkout = Path(trusted_checkout)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


raw = (Path(__file__).with_name("StageInputs.json")).read_bytes()
with (work / "Plan.json").open("xb") as f:
    f.write(raw)
require(digest(raw) == "42a0e176266f12b4600832b201b08969970095cfaf2bde5ee25069fb5eee4360", "source plan")
plan = json.loads(raw)


def load_pin(name):
    p = checkout / name
    require(p.resolve() == p and p.is_file() and 0 < p.stat().st_size <= 1048576, "pinned path")
    b = p.read_bytes()
    require(digest(b) == plan["sha256"][name], "pinned source")
    return b


def mod(name):
    ns = {"__file__": str(checkout / name), "__name__": "__kit_control__"}
    exec(compile(load_pin(name), str(checkout / name), "exec"), ns)
    return ns


read = mod("re/automation/NativeAcceptance/SolidWorksCom.py")["Member"]
start = mod("re/automation/ApplicationWorkers/WindowsIdentity.py")["process_start"]
owner = read(app, "GetProcessID")
created = start(owner)
build = str(read(app, "RevisionNumber"))
require(
    created and not read(app, "GetDocumentCount") and build == plan["build"],
    "unexpected application session " + build,
)
control = plan["control"]


def number():
    return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)


def measure(doc):
    bodies = doc.GetBodies2(0, False)
    require(bodies and len(bodies) == 1, "solid count")
    body = bodies[0]
    props = body.GetMassProperties(1.0)
    require(len(props) >= 6 and props[3] > 0, "mass properties")
    return {
        "centroid_mm": [v * 1000 for v in props[:3]],
        "volume_mm3": props[3] * 1e9,
        "faces": read(body, "GetFaceCount"),
        "edges": read(body, "GetEdgeCount"),
    }


def load_one(name, label, observer):
    require(not read(app, "GetDocumentCount") and start(owner) == created, "exclusive session changed")
    payload = load_pin(name)
    require(
        payload[4:8].hex() == "00000004" and bytes.fromhex("140006000800") in payload[8:96],
        "unexpected part format",
    )
    path = work / ((label + ".SLDPRT") if name == control else Path(name).name)
    with path.open("xb") as f:
        f.write(payload)
    err, warn = number(), number()
    doc = app.OpenDoc6(str(path), 1, 3, "", err, warn)
    require(doc is not None and Path(read(doc, "GetPathName")) == path, "scratch document expected")
    title = read(doc, "GetTitle")
    try:
        require(
            title and read(app, "GetDocumentCount") == 1 and read(doc, "IsOpenedReadOnly"), "read-only session"
        )
        row = {
            "name": Path(name).name,
            "sha256": plan["sha256"][name],
            "open": {"errors": int(err.value), "warnings": int(warn.value)},
        }
        require(not err.value and warn.value in (0, 2), "unexpected open diagnostics " + str(row["open"]))
        row.update(observer(doc))
        row["dirty"] = bool(read(doc, "GetSaveFlag"))
    finally:
        if Path(read(doc, "GetPathName")) == path and read(app, "GetDocumentCount") == 1:
            app.QuitDoc(title)
    require(
        not read(app, "GetDocumentCount") and path.read_bytes() == payload == load_pin(name),
        "unclean close or changed source",
    )
    return row


def calibrated(doc):
    require(doc.ForceRebuild3(False), "control rebuild")
    m = measure(doc)
    require(abs(m["volume_mm3"] - 881814.3482038013) <= 0.001, "control volume " + str(m["volume_mm3"]))
    return m


report = {
    "schema": 1,
    "build": build,
    "pid": owner,
    "started": created,
    "plan_sha256": digest(raw),
    "begin": time.time(),
    "background": app.UserControlBackground,
    "visible": app.Visible,
    "initial_user_control": app.UserControl,
}
require(report["background"] and not report["visible"], "background application required")
report["before"] = load_one(control, "Before", calibrated)
import base64

prior = Path(original_measurements)
require(
    prior.resolve() == prior and prior.is_file() and prior.stat().st_size == 5476719, "historical measurement path"
)
previous = prior.read_bytes()
require(
    digest(previous) == "4155be6166168634e5cc99b3ff9381f6cedce91ce54bc2a8407ba299972dfb12",
    "historical receipt changed",
)
report["historical_sha256"] = digest(previous)
old_rows = json.loads(previous)["run"]["observations"]
originals = {r["file"]: r for r in old_rows}
require(len(originals) == len(old_rows) == 11, "historical file roster")


def witness(document):
    historical = originals[filename]
    global step

    def mark(value):
        global step
        step = value

    def feature(name):
        item = document.FeatureByName(name)
        require(item is not None and str(item.Name) == name and not read(item, "IsSuppressed"), "missing " + name)
        return item

    def actual_support():
        sketch = read(feature("CutSketch"), "GetSpecificFeature2")
        kind = number()
        face = sketch.GetReferenceEntity(kind)
        require(face is not None and kind.value == 2, "cut sketch support")
        return face

    def resolved():
        code = number()
        face = document.Extension.GetObjectByPersistReference3(
            VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_UI1, ref), code
        )
        require(face is not None and code.value == 0, "unresolved persistent face " + str(code.value))
        return face

    def compare_identities(label, finished):
        mark(label + ": resolve historical faces")
        stage_face = resolved()
        old_support = historical["before_rebuild"]["support"]
        others = old_support["other_boss_faces"]["faces"]
        require(
            old_support["verified"]
            and historical["after_rebuild"]["support"]["reference_base64"] == old_support["reference_base64"]
            and len(others) == 5,
            "historical support record",
        )
        identities = []
        for i, source in enumerate([old_support, *others]):
            incoming = base64.b64decode(source["reference_base64"], validate=True)
            require(0 < len(incoming) <= 4096, "invalid old reference")
            code = number()
            old_id = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_UI1, incoming)
            current_id = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_UI1, ref)
            from_save = document.Extension.GetObjectByPersistReference3(old_id, code)
            require(from_save is not None and code.value == 0, "prior face not resolved " + str((i, code.value)))
            mark(label + ": compare old reference " + str(i))
            same = app.IsSame(stage_face, from_save)
            token_match = document.Extension.IsSamePersistentID(current_id, old_id)
            require(same == int(i == 0), "original face identity mismatch " + str((i, same)))
            owner = read(from_save, "GetFeature")
            require(
                owner is not None and app.IsSame(owner, feature("BlindBoss")) == 1, "prior face producer changed"
            )
            require(all(app.IsSame(earlier, from_save) == 0 for earlier in identities), "aliased historical faces")
            if finished:
                require(
                    math.dist(from_save.Normal, source["normal_world"]) <= 1e-9
                    and abs((read(from_save, "GetArea") - source["area_m2"]) * 1e6) <= 1e-8,
                    "historical face metrics changed",
                )
            identities.append(from_save)
            result_row = {
                "resolved": code.value,
                "object_match": same,
                "reference_match": token_match,
                "bytes_equal": incoming == ref,
            }
            data.setdefault("historical_faces", {}).setdefault(label, []).append(result_row)
        require(len(identities) == 6, "incomplete boss face comparison")

    def stage(label, check_sketch=True):
        mark(label + ": resolve support")
        face = resolved()
        if check_sketch:
            require(app.IsSame(face, actual_support()) == 1, "different support")
        mark(label + ": check boss")
        producer = read(face, "GetFeature")
        require(producer is not None and app.IsSame(producer, feature("BlindBoss")) == 1, "different cap producer")
        mark(label + ": geometry")
        normal = list(face.Normal)
        area = read(face, "GetArea") * 1e6
        require(
            len(normal) == 3 and abs(math.hypot(*normal) - 1) < 1e-8 and area > 0, "nonplanar or empty support"
        )
        compare_identities(label, label in ("as opened", "after rebuild"))
        return {
            "body": measure(document),
            "normal": normal,
            "area_mm2": area,
            "producer": str(producer.Name),
            "feature_id": read(producer, "GetID"),
            "matched_sketch": check_sketch,
        }

    mark("named features")
    boss = feature("BlindBoss")
    require(read(boss, "GetTypeName2") == "Extrusion", "unexpected base")
    name = "ThroughAllCut" if document.FeatureByName("ThroughAllCut") is not None else "BlindCut"
    cut = feature(name)
    mark("base and sketch tree")
    parents = [str(item.Name) for item in read(cut, "GetParents")]
    require(parents.count("CutSketch") == 1, "cut lacks unique sketch parent")
    data = {
        "cut": name,
        "cut_feature": read(cut, "GetID"),
        "boss_feature": read(boss, "GetID"),
        "base_creates_body": bool(read(boss, "IsBase2")),
        "parents": parents,
    }
    mark("read support")
    face = actual_support()
    mark("support persistent identity")
    ref = bytes(document.Extension.GetPersistReference3(face))
    require(0 < len(ref) <= 4096, "invalid persistent face")
    data["support_id_sha256"] = digest(ref)
    data["finished"] = stage("as opened")
    mark("cut definition")
    definition = read(cut, "GetDefinition")
    details = {"feature_scope": bool(definition.FeatureScope), "auto_select": bool(definition.AutoSelect)}
    mark("access selections")
    require(definition.AccessSelections(document, VARIANT(pythoncom.VT_DISPATCH, None)), "selection access")
    try:
        mark("scope policy")
        details.update(
            auto_during=bool(definition.AutoSelect),
            scope_during=bool(definition.FeatureScope),
            end_condition=definition.GetEndCondition(True),
            raw_depth_m=definition.GetDepth(True),
            reverse=bool(definition.ReverseDirection),
            both=bool(definition.BothDirections),
        )
        require(details["feature_scope"] == details["scope_during"], "changed feature scope")
        mark("scope body count")
        selected = list(definition.FeatureScopeBodies or ())
        count = read(definition, "GetFeatureScopeBodiesCount")
        require(count == len(selected), "inconsistent selection count")
        source = read(resolved(), "GetBody")
        matches = [app.IsSame(item, source) == 1 for item in selected]
        details.update(selected_count=count, selected_is_support_body=matches)
        data["selection"] = details
        data["pre_cut"] = stage("before cut")
    finally:
        read(definition, "ReleaseSelectionAccess")
    mark("roll to boss")
    manager = document.FeatureManager
    require(manager.EditRollback(4, "BlindBoss"), "failed rollback to boss")
    try:
        data["pre_sketch"] = stage("after boss", False)
    finally:
        require(manager.EditRollback(1, ""), "rollback not restored")
    mark("restore rebuild")
    require(document.ForceRebuild3(False), "rebuild after restoration")
    data["restored"] = stage("after rebuild")
    for key in ("pre_cut", "pre_sketch"):
        require(
            data[key]["area_mm2"] > data["finished"]["area_mm2"]
            and data[key]["body"]["volume_mm3"] > data["finished"]["body"]["volume_mm3"],
            "expected intact boss cap",
        )
    for x, y in [("finished", "restored"), ("pre_cut", "pre_sketch")]:
        require(
            abs(data[x]["area_mm2"] - data[y]["area_mm2"]) < 1e-6
            and abs(data[x]["body"]["volume_mm3"] - data[y]["body"]["volume_mm3"]) < 1e-6,
            "unaligned history stages",
        )
    return data


step = "before first case"
report["cases"] = []
names = sorted(name for name in plan["sha256"] if name.endswith(".SLDPRT") and name != control)
try:
    for index in range(11):
        filename = Path(names[index]).name
        step = "opening part " + str(index)
        report["cases"].append(load_one(names[index], "Part" + str(index), witness))
except Exception as failure:
    import traceback

    frames = traceback.extract_tb(failure.__traceback__)
    diagnostic = {
        "stage": step,
        "line": [i.lineno for i in frames if i.filename.endswith("script.py")],
        "kind": type(failure).__name__,
    }
    with (work / "StageError.json").open("x") as stream:
        json.dump(diagnostic, stream)
    raise
report["after"] = load_one(control, "After", calibrated)
require(not read(app, "GetDocumentCount") and start(owner) == created, "owned process changed")
report["finish"] = time.time()
report["status"] = "complete"
data = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
with (work / "StageReport.json").open("xb") as stream:
    stream.write(data)
result = {
    "status": "complete",
    "pid": owner,
    "started": created,
    "build": build,
    "report_sha256": digest(data),
    "before_mm3": report["before"]["volume_mm3"],
    "after_mm3": report["after"]["volume_mm3"],
    "cases": len(report.get("cases", [])),
}
