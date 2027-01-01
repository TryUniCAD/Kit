from AuditAct import require
from Extents import COMPONENT, REVISION
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Models.HistoryModel import HistoryModel
from convert.Formats.Fusion.EntityCodec.Model.CrossRef import CrossRef
from convert.Formats.Fusion.EntityCodec.Model.SegmentRef import SegmentRef
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from convert.adapters.Fusion.Native.Graph.GraphValues import ObjectFields


def records(segment):
    result = {}
    for record in segment.Records:
        if record.IsPrimary:
            require(record.ObjectId not in result, "duplicate primary")
            result[record.ObjectId] = {}
    for record in segment.Records:
        row = result[record.ObjectId]
        for group in record.Groups:
            for field in group.Fields:
                require(field.FieldName not in row, "ambiguous object field")
                row[field.FieldName] = field.Value
    return result


def body_chain(model, design, oid):
    body = design[oid]
    parent = body["rParent"]
    require(isinstance(parent, LocalRef) and parent == body["rGroupParent"], "body parent differs")
    collection = design[parent.ObjectId]
    component = design[collection["rParent"].ObjectId]
    serializer = design[collection["rBRepSerializer"].ObjectId]
    require(component["rBodies"] == serializer["rBodies"] == parent and all(
        collection[key].Items.count(LocalRef(oid)) == 1 for key in ("children", "groupChildren")
    ), "body is not owned by its collection")
    fragment = component["rDesignFragment"]
    anchor, = (i for i, row in design.items() if row.get("rBody") == LocalRef(oid) and "bodyUuid" in row)
    require(design[anchor]["bodyUuid"] == body["persistentId"] and design[anchor]["rParent"] == fragment
            and design[fragment.ObjectId]["dcBodies"].Items.count(LocalRef(anchor)) == 1, "body anchor differs")
    handle, = (e.First for e in serializer["mapBodyId"].Entries if e.Second == oid)
    histories = [b.History for b in model.Bodies if b.PartName == "Breps.BlobParts/" + serializer["partName"]]
    require(len(histories) == 1, "body history missing or ambiguous")
    history = histories[0]
    if isinstance(history, JournalModel):
        live = MakeLiveTable(history, history.Stream.CurrentStateId)
        require(sum(isinstance(live.Entities[i], BodyNode) and live.Entities[i].Prefix.EntityTag == handle
                    for i in live.LiveSlots) == 1, "body handle absent or ambiguous")
        state = live.StateId
    else:
        require(isinstance(history, HistoryModel) and history.Identity.BodyKey == handle
                and history.History.CurrentStateId == history.History.CurrentId == history.History.MaxStateId,
                "body identity or current state differs")
        state = history.History.CurrentId
    return dict(body=oid, collection=parent.ObjectId, anchor=anchor, handle=handle,
                history=type(history).__name__, state=state)


def ownership(model):
    design_segment, act = model.Segments[:2]
    design, rows = records(design_segment), records(act)
    sid = act.Metadata.Header.SegmentId
    did = design_segment.Metadata.Header.SegmentId
    table, = (r for r in rows.values() if "ACTTableEntries" in r)
    maps = {r.ObjectId for r in act.Records if r.IsPrimary and r.Groups[0].ClassGuid.upper() == REVISION}
    bindings = {}
    keys = set()
    for entry in table["ACTTableEntries"].Items:
        fields = ObjectFields(entry)
        ref, key = fields["rActData"], fields["tgtIdentifier"]
        require(isinstance(ref, LocalRef) and key not in keys and ref.ObjectId not in bindings
                and rows[ref.ObjectId]["actIdentifier"] == key, "local revision binding differs")
        keys.add(key)
        segment, oid = map(int, key.split("_"))
        require(segment in (sid, did) and key == f"{segment}_{oid}", "invalid local identifier")
        target = (rows if segment == sid else design)[oid]
        require(target["actIdentifier"] == key, "local target does not reciprocate")
        if segment == sid:
            front, back = ("designComponent", "rACTComponent") if "designComponent" in target else ("designInstance", "rACTInstance")
            link = target[front]
            require(link == SegmentRef(link.ObjectId, did) and design[link.ObjectId][back] == SegmentRef(oid, sid),
                    "design backlink differs")
        bindings[ref.ObjectId] = {"local": key}
    tables = set()
    for oid, row in rows.items():
        target = row.get("targetComponent")
        if not isinstance(target, CrossRef):
            continue
        ref = ObjectFields(row["ACTRef"])
        data, foreign = ref["rActData"], ref["actRefdTable"]
        require(ref["crossAsset"] is True and ref["owningEntity"] == LocalRef(oid)
                and ref["refdEntity"] == target and target.TypeGuid.upper() == COMPONENT
                and isinstance(data, LocalRef) and data.ObjectId not in bindings
                and isinstance(foreign, LocalRef) and foreign not in tables, "foreign reference differs")
        tables.add(foreign)
        context, = (c for c in act.Metadata.Contexts if c.Token == target.Token)
        remote = rows[foreign.ObjectId]
        key = f"{context.SegmentId}_{target.ObjectId}"
        tracked, = remote["ACTRefdTableEntries"].Entries
        value = ObjectFields(tracked.Second)
        roles = tuple(e.First for e in rows[data.ObjectId]["revGuidMap"].Entries)
        require(remote["RefdAssetGuid"] == context.AssetId and remote["RefdDocLinkName"] == context.LinkId
                and key == tracked.First == rows[data.ObjectId]["actIdentifier"]
                and value["referenceCount"] == 1 and len(set(roles)) == len(roles)
                and roles == ref["changeTypesToTrack"].Items == value["trackedTypes"].Items,
                "linked asset, identifier or tracked roles differ")
        bindings[data.ObjectId] = dict(instance=oid, table=foreign.ObjectId, foreign=key)
    require(maps == bindings.keys() and len(tables) == len(table["refdTables"].Items)
            and tables == set(table["refdTables"].Items), "revision or referenced table left unbound")
    last = act.Records[-1].ObjectId
    if last in maps:
        owner = bindings[last]
    else:
        require(act.Records[-1].Groups[0].ClassGuid.upper() == "A1F7759C-4C5A-410B-ADC7-305AB1E0AF2E"
                and LocalRef(last) in tables, "unexpected final ACT class")
        owner, = (dict(binding, revision=i) for i, binding in bindings.items() if binding.get("table") == last)
    result = dict(maps=len(maps), linked=len(tables), final=last, owner=owner)
    if not tables:
        result["history"] = body_chain(model, design, int(bindings[last]["local"].split("_")[1]))
    return result
