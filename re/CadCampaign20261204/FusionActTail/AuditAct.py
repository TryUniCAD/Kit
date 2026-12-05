from dataclasses import fields, is_dataclass
from hashlib import sha256
from itertools import chain
import json
from struct import unpack_from

from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.DocumentCodec.Records.MakeTargets import MakeTargets
from convert.Formats.Fusion.DocumentCodec.Records.MakeSegProfile import MakeSegProfile
from convert.Formats.Fusion.DocumentCodec.Records.ReadDocSchemas import ReadDocSchemas
from convert.Formats.Fusion.DocumentCodec.Records.DecodeSegment import DecodeSegment
from convert.Formats.Fusion.EntityCodec.EncodeEntities import EncodeEntities
from convert.Formats.Fusion.EntityCodec.Schema.BindProfile import BindProfile
from convert.Formats.Fusion.EntityCodec.Records.BindRecords import BindRecords
from convert.Formats.Fusion.EntityCodec.Records.RecordGroups import RecordGroups
from convert.Formats.Fusion.EntityCodec.Frame.ReadFrameMut import ReadFrameMut
from convert.Formats.Fusion.EntityCodec.Values.ReadValueMut import ReadValueMut
from convert.Formats.Fusion.MetaCursor import MetaCursor
from convert.Formats.Fusion.MetaIndex import SegmentKind
from convert.Formats.Fusion.SegmentCodec.Bulk.BulkRecord import BulkRecord


def require(value, message):
    if not value:
        raise ValueError(message)


def tree(value):
    if is_dataclass(value):
        return {
            "type": type(value).__name__,
            **{field.name: tree(getattr(value, field.name)) for field in fields(value)},
        }
    if isinstance(value, bytes):
        return {"bytes": len(value), "sha256": sha256(value).hexdigest()}
    if isinstance(value, (tuple, list)):
        return [tree(item) for item in value]
    return value


def fingerprint(value):
    return sha256(
        json.dumps(tree(value), sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def summary(value):
    if isinstance(value, str):
        return {
            "type": "text",
            "characters": len(value),
            "utf16_code_units": len(value.encode("utf-16le")) // 2,
            "sha256": sha256(value.encode()).hexdigest(),
        }
    if is_dataclass(value):
        return {
            "type": type(value).__name__,
            "fingerprint": fingerprint(value),
            **({"count": len(value.Entries)} if hasattr(value, "Entries") else {}),
        }
    return {"type": type(value).__name__, "fingerprint": fingerprint(value)}


def audit(raw):
    container, indexes = ReadIndexed(raw)
    selected = [
        i
        for i, index in enumerate(indexes)
        if index.Metadata.Header.Segment is SegmentKind.KAct
    ]
    require(len(selected) == 1, "expected one actual ACT segment")
    order = selected[0]
    index, stream = indexes[order], container.Streams[order]
    targets = tuple(MakeTargets(value.Metadata) for value in indexes)
    profile = MakeSegProfile(
        ReadDocSchemas(),
        index.Metadata,
        tuple(chain.from_iterable(targets[:order] + targets[order + 1 :])),
    )
    segment = DecodeSegment(stream.BulkData, index, profile)
    catalog = BindProfile(segment.Profile, segment.Metadata.Classes)
    records = tuple(
        BulkRecord(
            span.TypeCode,
            span.ObjectId,
            span.IsPrimary,
            stream.BulkData[span.PayloadOffset : span.EndOffset],
        )
        for span in index.Spans
    )
    scope = BindRecords(records, segment.Metadata.Classes)
    emitted = EncodeEntities(segment.Records, segment.Metadata.Classes, segment.Profile)
    require(
        len(records) == len(emitted) == len(index.Spans),
        "ACT physical/typed record census differs",
    )
    rows = []
    for number, (record, span, encoded) in enumerate(
        zip(records, index.Spans, emitted, strict=True)
    ):
        cursor = MetaCursor(record.Payload)
        frame = ReadFrameMut(cursor, record.IsPrimary, catalog)
        frame_end = cursor.Offset
        lineage = RecordGroups(record.ObjectId, record.TypeCode, scope, catalog)
        require(
            all(not group.IsOpaque for group in lineage),
            "ACT record has unqualified opaque group",
        )
        traces = []
        for group in lineage:
            for field in sorted(group.Members, key=lambda value: value.FieldName):
                if not field.IsSaved:
                    continue
                start = cursor.Offset
                value = ReadValueMut(cursor, field.ValueType, catalog, 1)
                traces.append(
                    {
                        "class_guid": group.ClassGuid,
                        "field": field.FieldName,
                        "wire": tree(field.ValueType),
                        "payload_start": start,
                        "payload_end": cursor.Offset,
                        "absolute_start": span.PayloadOffset + start,
                        "absolute_end": span.PayloadOffset + cursor.Offset,
                        "value_summary": summary(value),
                    }
                )
        require(
            cursor.Offset == len(encoded.Payload)
            and record.Payload[: cursor.Offset] == encoded.Payload,
            "typed ACT frame/member cursor does not reproduce original prefix",
        )
        last = number == len(records) - 1
        tail = record.Payload[cursor.Offset :]
        require(
            (last and tail == segment.BulkSlack) or (not last and not tail),
            "unowned bytes occur inside an ACT indexed record",
        )
        row = {
            "object_id": record.ObjectId,
            "class_guid": span.ClassGuid,
            "type_code": record.TypeCode,
            "is_primary": record.IsPrimary,
            "record_start": span.StartOffset,
            "payload_start": span.PayloadOffset,
            "indexed_end": span.EndOffset,
            "typed_end": span.PayloadOffset + cursor.Offset,
            "typed_payload_bytes": cursor.Offset,
            "frame_bytes": frame_end,
            "frame_fingerprint": fingerprint(frame),
            "typed_payload_sha256": sha256(encoded.Payload).hexdigest(),
            "fields": traces,
            "lineage": [
                {
                    "class_guid": group.ClassGuid,
                    "base_guid": group.BaseGuid,
                    "version": group.SchemaVersion,
                    "saved_members": [
                        field.FieldName for field in group.Members if field.IsSaved
                    ],
                }
                for group in lineage
            ],
            "tail_bytes": len(tail),
            "tail_sha256": sha256(tail).hexdigest() if tail else None,
        }
        rows.append(row)
    emitted_stream = EmitDocSegment(segment)
    require(
        emitted_stream.BulkData == stream.BulkData
        and emitted_stream.Metadata == stream.Metadata,
        "full ACT metadata/bulk re-emission differs",
    )
    primary_ids = {row.ObjectId for row in segment.Metadata.Primary}
    declared_ids = {
        owner for value in segment.Metadata.Classes for owner in value.OwnerIds
    }
    require(
        primary_ids == declared_ids
        and len(segment.Metadata.Primary) == len(primary_ids),
        "ACT metadata has unindexed or duplicate registered owner",
    )
    # tail bytes may expose private allocator data; publish only lengths and hashes
    tail = segment.BulkSlack
    candidates = []
    for offset in range(max(0, len(tail) - 14)):
        if offset + 4 > len(tail):
            continue
        count = unpack_from("<I", tail, offset)[0]
        if not 1 <= count <= 8 or offset + 12 + count > len(tail):
            continue
        code = tail[offset + 4 : offset + 4 + count]
        if not code.isdigit():
            continue
        value = int(code)
        if (
            not 256 <= value < 256 + len(segment.Metadata.Classes)
            or str(value).encode() != code
        ):
            continue
        identity = unpack_from("<Q", tail, offset + 4 + count)[0]
        candidates.append(
            {
                "tail_offset": offset,
                "type_code": value,
                "object_id": identity,
                "registered_owner": identity in declared_ids,
            }
        )
    return {
        "segment_id": stream.SegmentId,
        "bulk_bytes": len(stream.BulkData),
        "bulk_sha256": sha256(stream.BulkData).hexdigest(),
        "metadata_bytes": len(stream.Metadata),
        "metadata_sha256": sha256(stream.Metadata).hexdigest(),
        "record_count": len(rows),
        "registered_primary_owners": len(primary_ids),
        "continuation_count": len(segment.Metadata.Continuations),
        "stored_ids_count": len(segment.Metadata.StoredIds),
        "metadata_next_id": segment.Metadata.NextId,
        "metadata_reserved": segment.Metadata.Reserved,
        "header": tree(segment.Metadata.Header),
        "all_record_prefixes_exact": True,
        "all_nonfinal_records_closed": True,
        "full_metadata_and_bulk_reemit_exact": True,
        "records": rows,
        "final_tail_bytes": len(tail),
        "final_tail_sha256": sha256(tail).hexdigest() if tail else None,
        "tail_record_header_candidates": candidates,
        "tail_semantic_owner": None,
        "strict_qualified": False,
    }


def compare_records(first, second):
    old = {
        (row["object_id"], row["class_guid"], row["is_primary"]): row
        for row in first["records"]
    }
    new = {
        (row["object_id"], row["class_guid"], row["is_primary"]): row
        for row in second["records"]
    }
    comparisons = []
    for key in old.keys() & new.keys():
        a, b = old[key], new[key]
        fields = []
        for x, y in zip(a["fields"], b["fields"], strict=True):
            require(
                (x["class_guid"], x["field"]) == (y["class_guid"], y["field"]),
                "paired ACT field roster differs",
            )
            if (
                x["value_summary"] != y["value_summary"]
                or x["payload_end"] - x["payload_start"]
                != y["payload_end"] - y["payload_start"]
            ):
                fields.append(
                    {
                        "class_guid": x["class_guid"],
                        "field": x["field"],
                        "before_bytes": x["payload_end"] - x["payload_start"],
                        "after_bytes": y["payload_end"] - y["payload_start"],
                        "before": x["value_summary"],
                        "after": y["value_summary"],
                    }
                )
        comparisons.append(
            {
                "object_id": key[0],
                "class_guid": key[1],
                "is_primary": key[2],
                "start_delta": b["record_start"] - a["record_start"],
                "typed_payload_bytes_delta": b["typed_payload_bytes"]
                - a["typed_payload_bytes"],
                "typed_payload_equal": a["typed_payload_sha256"]
                == b["typed_payload_sha256"],
                "frame_equal": a["frame_fingerprint"] == b["frame_fingerprint"],
                "changed_fields": fields,
            }
        )
    return {
        "before_bulk_bytes": first["bulk_bytes"],
        "after_bulk_bytes": second["bulk_bytes"],
        "before_tail_bytes": first["final_tail_bytes"],
        "after_tail_bytes": second["final_tail_bytes"],
        "before_tail_sha256": first["final_tail_sha256"],
        "after_tail_sha256": second["final_tail_sha256"],
        "paired_record_count": len(comparisons),
        "only_before_record_keys": [
            list(key) for key in sorted(old.keys() - new.keys())
        ],
        "only_after_record_keys": [
            list(key) for key in sorted(new.keys() - old.keys())
        ],
        "records": sorted(
            comparisons,
            key=lambda row: (row["object_id"], row["class_guid"], row["is_primary"]),
        ),
    }


def test_hypotheses(before_raw, after_raw, before, after):
    def component_name(row):
        names = [
            field["value_summary"]
            for record in row["records"]
            if record["class_guid"] == "D956D02C-2806-4E57-8B2E-EFA323A5C2B8"
            for field in record["fields"]
            if field["field"] == "name"
        ]
        require(len(names) == 1, "hypothesis requires one actual ACT component name")
        return names[0]

    def bulk(raw):
        container, indexes = ReadIndexed(raw)
        slots = [
            i
            for i, index in enumerate(indexes)
            if index.Metadata.Header.Segment is SegmentKind.KAct
        ]
        require(len(slots) == 1, "pair requires exactly one ACT stream")
        return container.Streams[slots[0]].BulkData

    old, new = bulk(before_raw), bulk(after_raw)
    old_name, new_name = component_name(before), component_name(after)
    units_lost = old_name["utf16_code_units"] - new_name["utf16_code_units"]
    length = after["final_tail_bytes"]
    tail = new[-length:] if length else b""
    old_suffix = old[-length:] if length else b""
    previous_records = {
        (row["object_id"], row["class_guid"], row["is_primary"]): row
        for row in before["records"]
    }
    current_records = {
        (row["object_id"], row["class_guid"], row["is_primary"]): row
        for row in after["records"]
    }
    same_roster = previous_records.keys() == current_records.keys()
    other_widths = []
    for key in previous_records.keys() & current_records.keys():
        a, b = previous_records[key], current_records[key]
        fields_equal = len(a["fields"]) == len(b["fields"])
        named_width_delta = 0
        for x, y in zip(a["fields"], b["fields"], strict=True):
            same_field = (x["class_guid"], x["field"]) == (y["class_guid"], y["field"])
            delta = (y["payload_end"] - y["payload_start"]) - (
                x["payload_end"] - x["payload_start"]
            )
            if (
                same_field
                and key[1] == "D956D02C-2806-4E57-8B2E-EFA323A5C2B8"
                and x["field"] == "name"
            ):
                named_width_delta = delta
            else:
                fields_equal = fields_equal and same_field and delta == 0
        other_widths.append(
            {
                "object_id": key[0],
                "class_guid": key[1],
                "non_name_field_widths_unchanged": fields_equal,
                "frame_width_unchanged": a["frame_bytes"] == b["frame_bytes"],
                "record_header_width_unchanged": a["payload_start"] - a["record_start"]
                == b["payload_start"] - b["record_start"],
                "typed_payload_delta_equals_its_name_delta": b["typed_payload_bytes"]
                - a["typed_payload_bytes"]
                == named_width_delta,
            }
        )
    all_other_widths_unchanged = same_roster and all(
        all(
            row[name]
            for name in [
                "non_name_field_widths_unchanged",
                "frame_width_unchanged",
                "record_header_width_unchanged",
                "typed_payload_delta_equals_its_name_delta",
            ]
        )
        for row in other_widths
    )
    result = compare_records(before, after)
    result.update(
        {
            "record_census_unchanged": same_roster,
            "other_width_checks": sorted(
                other_widths, key=lambda row: (row["object_id"], row["class_guid"])
            ),
            "all_non_name_field_frame_and_header_widths_unchanged": all_other_widths_unchanged,
            "expected_cumulative_tail_bytes": before["final_tail_bytes"]
            + 2 * units_lost,
            "cumulative_capacity_length_hypothesis_matches_with_width_guards": all_other_widths_unchanged
            and length == before["final_tail_bytes"] + 2 * units_lost,
            "prior_component_name": old_name,
            "current_component_name": new_name,
            "prior_name_code_units_minus_current": units_lost,
            "expected_tail_bytes_from_name_only": 2 * units_lost,
            "name_only_tail_length_hypothesis_matches": length == 2 * units_lost,
            "tail_length_increase": length - before["final_tail_bytes"],
            "incremental_tail_length_matches_name_loss": length
            - before["final_tail_bytes"]
            == 2 * units_lost,
            "exact_current_tail_equals_prior_bulk_suffix": tail == old_suffix,
            "suffix_comparison_is_nonempty": bool(length),
            "prior_suffix_sha256": sha256(old_suffix).hexdigest() if length else None,
            "current_tail_sha256": sha256(tail).hexdigest() if length else None,
            "current_typed_end_delta": after["records"][-1]["typed_end"]
            - before["records"][-1]["typed_end"],
            "prior_bulk_capacity_minus_current_typed_end": len(old)
            - after["records"][-1]["typed_end"],
            "same_bulk_byte_length": len(old) == len(new),
            "semantic_conclusion": "hypothesis results only; no tail field owner or stale-buffer rule established",
        }
    )
    return result
