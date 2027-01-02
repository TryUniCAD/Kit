from collections import Counter
from dataclasses import fields, is_dataclass, replace

from AuditAct import require
from convert.Formats.Fusion.DocumentCodec.Records.DecodeSegment import DecodeSegment
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.EntityCodec.Model.EntityGroup import EntityGroup
from convert.Formats.Fusion.EntityCodec.Schema.BindProfile import BindProfile


def groups(value):
    if isinstance(value, EntityGroup):
        yield value
    if isinstance(value, tuple):
        for item in value:
            yield from groups(item)
    elif is_dataclass(value):
        for field in fields(value):
            yield from groups(getattr(value, field.name))


def inspect(segment, reflection, versions, old):
    metadata = {e.ClassGuid.upper(): e for e in segment.Metadata.Classes}
    selected = {c.ClassGuid.upper(): c for c in segment.Profile.Classes}
    observed = Counter()
    for group in groups(segment.Records):
        guid = group.ClassGuid.upper()
        if guid not in reflection:
            continue
        entry, schema, registered = metadata[guid], selected[guid], reflection[guid]
        name = registered["name"].removesuffix("MetaType")
        version = versions[name][0 if old else 1]
        require(entry.SchemaVersion == schema.SchemaVersion == version
                and entry.BaseGuid.upper() == (registered["base_identifier"] or "").upper()
                and entry.ClassSpace == registered["addin"] and group.Opaque is None, "profile differs for " + name)
        lookup, = (x for x in registered["member_set_lookups"] if x["lookup_version"] == version)
        own, = (s for s in lookup["member_sets"] if s["relation"] == "own")
        require(own["initialized"] and own["version_resolution"] == "exact_member_set_lookup"
                and own["metatype_identifier"].upper() == guid, "missing exact registration")
        expected = sorted(f["name"] for f in own["members"] if f["option_mask"] & 1)
        require(expected == sorted(f.FieldName for f in schema.Members if f.IsSaved)
                == [f.FieldName for f in group.Fields], "saved field set differs for " + name)
        values = {f.FieldName: f.Value for f in group.Fields}
        if name == "DRMatrix":
            shape, = (f.ValueType for f in schema.Members if f.FieldName == "arcLengthForPeriodicFace")
            require(shape.KindValue == ("f64" if old else "ref"), "periodic arc type differs")
        if name == "BaseOccurrencePathValue":
            if old:
                shape, = (f.ValueType for f in schema.Members if f.FieldName == "instanceIndices")
                require(shape.KindValue == "sequence" and shape.Arguments[0].KindValue == "u32",
                        "occurrence index type differs")
                if values["instanceIndices"].Items:
                    observed["nonemptyIndices"] += 1
            else:
                require("passiveOccurrencePath" in values, "missing passive path")
        observed[name] += 1
    require(all(observed[name] for name in versions), "not all five classes instantiated")
    return observed


def substitute(segment, stream, index, current, reflection):
    newer = {c.ClassGuid.upper(): c for c in current.Profile.Classes}
    present = {c.ClassGuid.upper() for c in segment.Profile.Classes}
    results = {}
    for guid, row in reflection.items():
        classes = tuple(replace(newer[guid], SchemaVersion=c.SchemaVersion) if c.ClassGuid.upper() == guid else c
                        for c in segment.Profile.Classes)
        passive = "C7F1A2B3-4D5E-6F70-8190-A1B2C3D4E5F6"
        if row["name"] == "BaseOccurrencePathValueMetaType" and passive not in present:
            classes += (newer[passive],)
        profile = replace(segment.Profile, Classes=classes)
        BindProfile(profile, segment.Metadata.Classes)
        try:
            candidate = DecodeSegment(stream.BulkData, index, profile)
        except ValueError as error:
            result = "refused: " + str(error)
        else:
            require(candidate.Records != segment.Records, "layout substitution did not exercise changed fields")
            result = "same bytes, different fields" if EmitDocSegment(candidate) == stream else "different bytes"
        results[row["name"].removesuffix("MetaType")] = result
    return results


def resave(before, after, reflection):
    from convert.adapters.Fusion.Native.Graph.GraphValues import ObjectFields

    def values(segment):
        result = {}
        for record in segment.Records:
            for group in groups(record.Groups):
                guid = group.ClassGuid.upper()
                if guid in reflection:
                    key = record.ObjectId, reflection[guid]["name"].removesuffix("MetaType")
                    require(key not in result, "ambiguous class instance")
                    result[key] = {f.FieldName: f.Value for f in group.Fields}
        return result

    left, right = values(before), values(after)
    require(left.keys() == right.keys(), "resave identities differ")
    counts = Counter()
    for key, fields_before in left.items():
        name = key[1]
        now = right[key]
        if name == "BaseOccurrencePathValue":
            sequence = fields_before["instanceIndices"].Items
            require(sequence == ObjectFields(now["passiveOccurrencePath"])["instanceIds"].Items,
                    "resaved path sequence differs")
            counts["nonemptyPaths"] += bool(sequence)
        if name == "Parameter":
            require(now["isExternal"] is False, "unexpected external parameter")
        if name == "ComponentBaseInstance":
            require(now["initialTransform"] == fields_before["transform"] == now["transform"], "placement differs")
            counts["nonidentityTransforms"] += now["transform"].Entries is not None
        if name == "DRMatrix":
            require(fields_before["arcLengthForPeriodicFace"] == 0.0 and now["arcLengthForPeriodicFace"] is None,
                    "unexpected periodic arc conversion")
        if name == "PMISettings":
            require(all(now[k] == v for k, v in fields_before.items()), "common PMI settings differ")
            counts["addedSettings"] = len(now.keys() - fields_before.keys())
        counts[name] += 1
    return counts
