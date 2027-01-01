from dataclasses import replace
from hashlib import sha256

from AuditAct import audit, require
from Extents import COMPONENT, keys
from convert.Formats.Fusion.ContainerCodec.CheckStreams import CheckStreams
from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.Records.DecodeSegment import DecodeSegment
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from convert.Formats.Fusion.MetaIndex import SegmentKind


def displacement(old, new):
    require(keys(old) == keys(new), "record roster changed")
    shift = 0
    names = []
    for left, right in zip(old["records"], new["records"], strict=True):
        require(left["lineage"] == right["lineage"] and left["frame_bytes"] == right["frame_bytes"]
                and all(left[key] + shift == right[key] for key in ("record_start", "payload_start")),
                "ACT schema, frame or record displacement differs")
        for a, b in zip(left["fields"], right["fields"], strict=True):
            require(all(a[key] == b[key] for key in ("class_guid", "field", "wire"))
                    and a["absolute_start"] + shift == b["absolute_start"], "ACT field displacement differs")
            if a["class_guid"].upper() == COMPONENT and a["field"] == "name":
                before, after = (x["value_summary"]["utf16_code_units"] for x in (a, b))
                names.append((left["object_id"], before, after))
                shift += 2 * (after - before)
            require(a["absolute_end"] + shift == b["absolute_end"], "unexpected ACT field width change")
        require(left["typed_end"] + shift == right["typed_end"], "typed ACT end differs")
    predicted = max(0, old["final_tail_bytes"] - shift)
    require(names and new["final_tail_bytes"] == predicted, "residual prediction differs")
    return dict(names=names, shift=shift, prior=old["final_tail_bytes"], residual=predicted)


def contrast(case, assets):
    raw = assets[case["source"]]
    require(case["status"] == "accepted", "unaccepted source pair")
    before = audit(raw)
    other = assets[case["output"]]
    require(sha256(other).hexdigest() == case["output_sha256"], "reconstructed control differs")
    inputs = []
    for data in (raw, other):
        stream, = (s for s in ReadIndexed(data)[0].Streams if s.SegmentId == before["segment_id"])
        inputs.append(stream)
    require(inputs[0] == inputs[1], "resave inputs have different ACT metadata or bulk")
    variants = []
    for expected, row in zip(("Control", "Reemitted"), case["variants"], strict=True):
        data = assets[row["saved"]]
        source = sha256(raw).hexdigest() if expected == "Control" else case["output_sha256"]
        require(row["name"] == expected and row["status"] == "accepted" and source == row["source_sha256"]
                and sha256(data).hexdigest() == row["saved_sha256"], "resave provenance differs")
        current = audit(data)
        stream, = (s for s in ReadIndexed(data)[0].Streams if s.SegmentId == current["segment_id"])
        final = current["records"][-1]
        variants.append((stream.BulkData[:final["typed_end"]], final["typed_payload_sha256"],
                         current["final_tail_sha256"], displacement(before, current)))
    left, right = variants
    require(left[3] == right[3], "paired resave layouts differ")
    return dict(**left[3], equal_prefix=left[0] == right[0], equal_final_payload=left[1] == right[1],
                equal_residual=left[2] == right[2] if left[2] else None)


def boundary(raw, model):
    evidence = audit(raw)
    container, indexes = ReadIndexed(raw)
    segment, = (s for s in model.Segments if s.Metadata.Header.Segment is SegmentKind.KAct)
    stream, slot, index = next((s, t, i) for s, t, i in zip(container.Streams, container.Asset.Segments, indexes, strict=True)
                               if s.SegmentId == evidence["segment_id"])
    pos = evidence["records"][-1]["typed_end"]
    prefix = stream.BulkData[:pos]
    require(len(stream.BulkData) == pos + 2 and stream.BulkData[pos:] == segment.BulkSlack
            and EmitDocSegment(replace(segment, BulkSlack=b"")) == replace(stream, BulkData=prefix),
            "suffix not isolated from typed records and metadata")
    for suffix in (b"", bytes(b ^ 255 for b in segment.BulkSlack)):
        changed = replace(stream, BulkData=prefix + suffix)
        parsed = CheckStreams(changed, slot)
        require(parsed.Metadata == index.Metadata and parsed.Spans[:-1] == index.Spans[:-1]
                and replace(parsed.Spans[-1], EndOffset=len(stream.BulkData)) == index.Spans[-1]
                and DecodeSegment(changed.BulkData, parsed, segment.Profile) == replace(segment, BulkSlack=suffix),
                "suffix intervention changed typed content")
    shortened = replace(stream, BulkData=prefix[:-1])
    try:
        DecodeSegment(shortened.BulkData, CheckStreams(shortened, slot), segment.Profile)
    except ValueError as error:
        return dict(typed=pos, physical=len(stream.BulkData), truncation=str(error),
                    residual_sha256=evidence["final_tail_sha256"])
    raise ValueError("truncating the typed identifier was accepted")
