from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile

from AuditAct import audit, compare_records, require, test_hypotheses
from InferenceGrid.CountedText import field
from Records import digest
from VerifyOwners import negatives, resolve_owner
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph

REVISION = "ABC8C0E3-50FB-4E8C-AFF3-116759A36073"
COMPONENT = "D956D02C-2806-4E57-8B2E-EFA323A5C2B8"
STREAM = "FusionAssetName[Active]/FusionACTSegmentType1/"
UNKNOWN = "Unknown native Fusion entity class "
REFUSALS = {
    "body owner history representation remains unsupported",
    UNKNOWN + "78B9DEFC-DA1C-4ED0-A395-40890BDAE590 in segment 0, object 254",
    UNKNOWN + "2D6E13A1-BBEF-4FB3-9277-00D99F634136 in segment 0, object 204",
}


def owner_boundary(raw, act):
    try:
        model = ReadDocument(raw)
        graph = BuildGraph(model)
        owner = resolve_owner(model, graph)
    except ValueError as error:
        if str(error) not in REFUSALS:
            raise
        return {"record_owner_closed": False, "reason": str(error)}, []
    final = act["records"][-1]
    identifier, = (m for m in final["fields"] if m["field"] == "actIdentifier")
    sid = act["segment_id"]
    component = graph.OneClass("ACTComponent", sid)
    require(
        graph.Resolve(component.Fields["designComponent"], sid) == graph.OneClass("FusionComponent", 0)
        and owner["ACT_segment_id"] == sid and owner["final_record_id"] == final["object_id"]
        and owner["record_owner_closed"] and not owner["tail_semantic_owner_proven"]
        and sha256(owner["act_identifier"].encode()).hexdigest() == identifier["value_summary"]["sha256"]
        and owner["retained_tail_bytes"] == act["final_tail_bytes"]
        and owner["retained_tail_sha256"] == act["final_tail_sha256"],
        "typed ACT record and document owner disagree",
    )
    return owner, negatives(model, graph, owner) if owner["body_chain"] else []


def keys(act):
    return [(r["object_id"], r["class_guid"], r["is_primary"]) for r in act["records"]]


def revision_map(bulk, row):
    mapping, identifier = row["fields"]
    pos = row["payload_start"] + row["frame_bytes"]
    count = int.from_bytes(bulk[pos:pos + 4], "little")
    require(mapping["field"] == "revGuidMap" and identifier["field"] == "actIdentifier"
            and count == mapping["value_summary"]["count"], "revision map layout differs")
    pos += 4
    roles = {}
    for _ in range(count):
        role = field(bulk, pos, 4, "little", "ascii")
        require(role and role["value"] not in roles, "invalid or repeated revision role")
        value = field(bulk, role["end"], 4, "little", "utf-16le")
        require(value, "unsupported counted revision value")
        roles[role["value"]] = sha256(value["value"].encode()).hexdigest()
        pos = value["end"]
    target = field(bulk, pos, 4, "little", "utf-16le")
    require(target and pos == mapping["absolute_end"] == identifier["absolute_start"]
            and sha256(target["value"].encode()).hexdigest() == identifier["value_summary"]["sha256"]
            and target["end"] == row["typed_end"], "counted revision fields disagree with typed cursor")
    return roles


def measure(raw):
    act = audit(raw)
    require(len({r["object_id"] for r in act["records"]}) == act["record_count"]
            and all(r["is_primary"] for r in act["records"]), "requires unique primary ACT records")
    with ZipFile(BytesIO(raw)) as archive:
        for member, label in (("MetaStream.dat", "metadata"), ("BulkStream.dat", "bulk")):
            item, = (item for item in archive.infolist() if item.filename == STREAM + member)
            require(item.file_size == act[label + "_bytes"], "ACT member length differs")
            data = archive.read(item)
            require(len(data) == item.file_size and sha256(data).hexdigest() == act[label + "_sha256"],
                    "ACT member bytes differ")
            if label == "bulk":
                bulk = data

    pos = headers = frames = members = 0
    names = []
    revisions = {}
    for row in act["records"]:
        code = field(bulk, pos, 4, "little", "ascii")
        require(code and pos == row["record_start"] and code["value"] == str(row["type_code"])
                and code["end"] + 8 == row["payload_start"]
                and int.from_bytes(bulk[code["end"]:code["end"] + 8], "little") == row["object_id"],
                "ACT header or contiguous record boundary differs")
        headers += row["payload_start"] - pos
        frames += row["frame_bytes"]
        start = row["payload_start"]
        pos = start + row["frame_bytes"]
        for member in row["fields"]:
            end = start + member["payload_end"]
            require(pos == member["absolute_start"] == start + member["payload_start"]
                    and pos <= end == member["absolute_end"] <= row["indexed_end"],
                    "overlapping or unaccounted ACT member")
            if row["class_guid"] == COMPONENT and member["field"] == "name":
                text = field(bulk, pos, 4, "little", "utf-16le")
                units = member["value_summary"]["utf16_code_units"]
                require(text and text["end"] == end == pos + 4 + 2 * units
                        and sha256(text["value"].encode()).hexdigest() == member["value_summary"]["sha256"],
                        "unsupported or inconsistent counted ACT name")
                names.append({"id": row["object_id"], "start": pos, "end": end, "units": units})
            members += end - pos
            pos = end
        require(pos == row["typed_end"] == start + row["typed_payload_bytes"]
                and sha256(bulk[start:pos]).hexdigest() == row["typed_payload_sha256"]
                and pos + row["tail_bytes"] == row["indexed_end"],
                "typed ACT payload differs from the original byte range")
        if row["class_guid"] == REVISION:
            revisions[str(row["object_id"])] = revision_map(bulk, row)
    final = act["records"][-1]
    residual = bulk[pos:]
    require(headers + frames + members == pos and final["indexed_end"] == len(bulk)
            and len(residual) == final["tail_bytes"] == act["final_tail_bytes"]
            and (sha256(residual).hexdigest() if residual else None) == act["final_tail_sha256"]
            and not act["tail_record_header_candidates"] and not act["strict_qualified"],
            "unaccounted or ambiguous ACT suffix")
    owner, refusals = owner_boundary(raw, act)
    if owner["record_owner_closed"]:
        require(revisions[str(final["object_id"])] == owner["revision_role_value_hashes"],
                "counted revision roles disagree with graph owner")
    summary = {
        "revision_maps": len(revisions), "final_frame_bytes": final["frame_bytes"],
        "final_member_ends": {m["field"]: m["absolute_end"] for m in final["fields"]},
        "records": act["record_count"], "headers": headers, "frames": frames, "members": members,
        "names": names, "bulk_end": len(bulk), "typed_end": pos,
        "residual_bytes": len(residual), "residual_sha256": act["final_tail_sha256"],
        "final": {key: final[key] for key in ("object_id", "class_guid", "record_start", "payload_start",
                                               "typed_payload_bytes", "typed_payload_sha256")},
        "owner": {
            "target": owner["target_class"], "identifier": owner["act_identifier"],
            "body_uuid_sha256": (owner["body_chain"] or {}).get("body_uuid_sha256"),
        } if owner["record_owner_closed"] else {"refusal": owner["reason"]},
        "graph_refusals": len(refusals),
    }
    return summary, {"audit": act, "owner": owner, "contradictions": refusals, "revisions": revisions}


def same_body(before, after):
    return bool(before.get("body_uuid_sha256")) and before == after


def compare(first, second, raw, summaries, details):
    old, new = summaries[first], summaries[second]
    a, b = details[first]["audit"], details[second]["audit"]
    guard = None
    if len(old["names"]) != 1 or len(new["names"]) != 1:
        guard = "requires exactly one ACT component name"
        changes = compare_records(a, b)
    else:
        changes = test_hypotheses(raw[first], raw[second], a, b)
        if keys(a) != keys(b):
            guard = "ordered record identities differ"
        elif not changes["all_non_name_field_frame_and_header_widths_unchanged"]:
            guard = "non-name width differs"
        elif any(x["lineage"] != y["lineage"]
                 or [m["wire"] for m in x["fields"]] != [m["wire"] for m in y["fields"]]
                 for x, y in zip(a["records"], b["records"], strict=True)):
            guard = "record schema differs"
    left = dict(zip(keys(a), a["records"], strict=True))
    right = dict(zip(keys(b), b["records"], strict=True))
    shared = left.keys() & right.keys()
    added = {str(k[0]): r["typed_end"] - r["record_start"] for k, r in right.items() if k not in left}
    removed = {str(k[0]): r["typed_end"] - r["record_start"] for k, r in left.items() if k not in right}
    header_delta = sum(
        right[k]["payload_start"] - right[k]["record_start"]
        - (left[k]["payload_start"] - left[k]["record_start"]) for k in shared
    )
    typed = new["typed_end"] - old["typed_end"]
    physical = new["bulk_end"] - old["bulk_end"]
    matched = sum(r["typed_payload_bytes_delta"] for r in changes["records"])
    require(typed == header_delta + matched + sum(added.values()) - sum(removed.values())
            and physical == typed + new["residual_bytes"] - old["residual_bytes"],
            "unbalanced ACT differential")
    same_final = keys(a)[-1] == keys(b)[-1]
    before_maps, after_maps = details[first]["revisions"], details[second]["revisions"]
    changed_roles = {
        int(record): sorted(role for role in before_maps[record].keys() | after_maps[record].keys()
                       if before_maps[record].get(role) != after_maps[record].get(role))
        for record in before_maps.keys() & after_maps.keys()
    }
    changed_maps = {r["object_id"] for r in changes["records"]
                    if any(m["field"] == "revGuidMap" for m in r["changed_fields"])}
    require(changed_maps == {k for k, roles in changed_roles.items() if roles},
            "counted role changes disagree with typed map comparison")
    result = {
        "before": first, "after": second, "typed_delta_bytes": typed, "physical_delta_bytes": physical,
        "residual_bytes": new["residual_bytes"], "added_record_bytes": added, "removed_record_bytes": removed,
        "common_header_delta": header_delta, "common_payload_delta": matched,
        "type_codes_reassigned": sorted(k[0] for k in shared if left[k]["type_code"] != right[k]["type_code"]),
        "changed_payloads": [r["object_id"] for r in changes["records"] if not r["typed_payload_equal"]],
        "final_start_shift": new["final"]["record_start"] - old["final"]["record_start"] if same_final else None,
        "changed_revision_maps": sorted(changed_maps),
        "final_changed_roles": changed_roles.get(new["final"]["object_id"]) if same_final else None,
        "same_body_verified": same_body(old["owner"], new["owner"]),
        "guard_refusal": guard,
        "prediction": None,
        "comparison_sha256": digest(changes),
    }
    if guard:
        return result, changes
    delta = 2 * (new["names"][0]["units"] - old["names"][0]["units"])
    end = old["typed_end"] + delta
    capacity = max(old["bulk_end"], end)
    require(old["names"][0]["id"] == new["names"][0]["id"]
            and changes["expected_cumulative_tail_bytes"] == old["bulk_end"] - end
            and all(right[k]["record_start"] - r["record_start"]
                    == (delta if r["record_start"] >= old["names"][0]["end"] else 0)
                    for k, r in left.items()),
            "name change does not account for each ACT record displacement")
    result["prediction"] = {
        "typed_end": end, "bulk_end": capacity, "residual_bytes": capacity - end,
        "matches": end == new["typed_end"] and capacity == new["bulk_end"]
                   and capacity - end == new["residual_bytes"],
        "without_floor": changes["expected_cumulative_tail_bytes"],
        "name_only": changes["expected_tail_bytes_from_name_only"],
        "prior_suffix_equal": changes["exact_current_tail_equals_prior_bulk_suffix"]
                              if changes["suffix_comparison_is_nonempty"] else None,
    }
    return result, changes
