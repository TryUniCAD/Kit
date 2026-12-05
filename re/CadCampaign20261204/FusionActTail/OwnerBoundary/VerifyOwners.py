import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


def encoded(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def resolve_owner(model, graph):
    from convert.adapters.Fusion.Native.Graph.GraphValues import (
        SeriesItems,
        ObjectFields,
        MappingItems,
    )
    from convert.Formats.Fusion.MetaIndex import SegmentKind
    from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
    from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import (
        MakeLiveTable,
    )
    from convert.Formats.Fusion.BrepCodec.Prism.Models.PrismHistory import PrismHistory

    segments = [
        x for x in model.Segments if x.Metadata.Header.Segment is SegmentKind.KAct
    ]
    require(len(segments) == 1, "owner boundary requires one ACT segment")
    segment = segments[0]
    sid = segment.Metadata.Header.SegmentId
    table = graph.OneClass("ACTTable", sid)
    require(
        not SeriesItems(table.Fields["refdTables"]),
        "cross-asset ACT tables remain unsupported",
    )
    entries = [ObjectFields(x) for x in SeriesItems(table.Fields["ACTTableEntries"])]
    require(
        all(set(x) == {"rActData", "tgtIdentifier"} for x in entries),
        "ACT table entry has unknown owner fields",
    )
    keys = [x["tgtIdentifier"] for x in entries]
    data = [graph.Resolve(x["rActData"], sid) for x in entries]
    require(
        len(set(keys)) == len(keys)
        and len({x.Identity for x in data}) == len(data)
        and {x.Identity for x in data}
        == {x.Identity for x in graph.ByClass("RevGUIDACTDataMany", sid)},
        "ACT table does not uniquely exhaust named revision owners",
    )
    targets = []
    for key, node in zip(keys, data, strict=True):
        require(
            node.Fields["actIdentifier"] == key
            and set(node.Fields) == {"actIdentifier", "revGuidMap"},
            "ACT table and revision record key disagree",
        )
        match = re.fullmatch(r"(0|[1-9][0-9]*)_(0|[1-9][0-9]*)", key)
        require(
            match is not None,
            "ACT target identifier is not canonical segment/object identity",
        )
        identity = tuple(int(x) for x in match.groups())
        target = graph.Nodes.get(identity)
        require(
            target is not None and target.Fields["actIdentifier"] == key,
            "ACT target does not reciprocate actual identity",
        )
        targets.append(target)
    last = segment.Records[-1]
    require(last.IsPrimary, "final ACT record is not a primary owner")
    final = graph.Nodes[(sid, last.ObjectId)]
    indices = [i for i, node in enumerate(data) if node == final]
    require(len(indices) == 1, "final ACT record has no unique table owner")
    selected = indices[0]
    target = targets[selected]
    roles = MappingItems(final.Fields["revGuidMap"])
    require(
        len({p.First for p in roles}) == len(roles), "duplicate named revision role"
    )
    body_chain = None
    if target.ClassName == "Body":
        parent = graph.Resolve(target.Fields["rParent"], target.SegmentId)
        require(
            parent.ClassName == "Bodies"
            and graph.Resolve(target.Fields["rGroupParent"], target.SegmentId)
            == parent,
            "body collection ownership differs",
        )
        component = graph.Resolve(parent.Fields["rParent"], parent.SegmentId)
        require(
            component.ClassName == "FusionComponent"
            and graph.Resolve(component.Fields["rBodies"], component.SegmentId)
            == parent,
            "body component backlink differs",
        )
        for field in ["children", "groupChildren"]:
            require(
                target
                in [
                    graph.Resolve(ref, parent.SegmentId)
                    for ref in SeriesItems(parent.Fields[field])
                ],
                "body absent from owning collection",
            )
        anchors = [
            x
            for x in graph.ByClass("DcBody", target.SegmentId)
            if graph.Resolve(x.Fields["rBody"], x.SegmentId) == target
        ]
        require(
            len(anchors) == 1
            and anchors[0].Fields["bodyUuid"] == target.Fields["persistentId"],
            "body persistent identity/anchor differs",
        )
        anchor = anchors[0]
        fragment = graph.Resolve(anchor.Fields["rParent"], anchor.SegmentId)
        require(
            fragment
            == graph.Resolve(component.Fields["rDesignFragment"], component.SegmentId)
            and anchor
            in [
                graph.Resolve(ref, fragment.SegmentId)
                for ref in SeriesItems(fragment.Fields["dcBodies"])
            ],
            "body fragment anchor ownership differs",
        )
        serializer = graph.Resolve(parent.Fields["rBRepSerializer"], parent.SegmentId)
        require(
            serializer.ClassName == "BRepHistorySerializer"
            and graph.Resolve(serializer.Fields["rBodies"], serializer.SegmentId)
            == parent,
            "serializer collection backlink differs",
        )
        histories = [
            x
            for x in model.Bodies
            if x.PartName == "Breps.BlobParts/" + serializer.Fields["partName"]
        ]
        handles = [
            p.First
            for p in MappingItems(serializer.Fields["mapBodyId"])
            if p.Second == target.ObjectId
        ]
        require(
            len(histories) == len(handles) == 1,
            "body history/serializer handle is not unique",
        )
        history = histories[0].History
        handle = handles[0]
        if isinstance(history, JournalModel):
            live = MakeLiveTable(history, history.Stream.CurrentStateId)
            bodies = [
                slot
                for slot in live.LiveSlots
                if isinstance(live.Entities[slot], BodyNode)
                and live.Entities[slot].Prefix.EntityTag == handle
            ]
            require(
                len(bodies) == 1,
                "current journal does not own the selected body handle",
            )
            history_proof = {
                "kind": "JournalModel",
                "current_state": live.StateId,
                "body_slot": bodies[0],
                "body_record": live.Records[bodies[0]],
            }
        elif isinstance(history, PrismHistory):
            require(
                history.Identity.BodyKey == handle
                and history.History.CurrentStateId
                == history.History.CurrentId
                == history.History.MaxStateId,
                "typed prism identity/state differs from serializer",
            )
            history_proof = {
                "kind": "PrismHistory",
                "current_state": history.History.CurrentStateId,
                "typed_identity_body_key": history.Identity.BodyKey,
            }
        else:
            raise ValueError("body owner history representation remains unsupported")
        body_chain = {
            "component_id": component.ObjectId,
            "collection_id": parent.ObjectId,
            "anchor_id": anchor.ObjectId,
            "fragment_id": fragment.ObjectId,
            "serializer_id": serializer.ObjectId,
            "actual_body_handle": handle,
            "history_part_sha256": sha256(histories[0].PartName.encode()).hexdigest(),
            "history": history_proof,
            "body_uuid_sha256": sha256(
                target.Fields["persistentId"].encode()
            ).hexdigest(),
        }
    return {
        "table_id": table.ObjectId,
        "ACT_segment_id": sid,
        "table_entry_count": len(entries),
        "final_record_id": final.ObjectId,
        "final_record_class": final.ClassName,
        "act_identifier": keys[selected],
        "target_segment_id": target.SegmentId,
        "target_object_id": target.ObjectId,
        "target_class": target.ClassName,
        "record_owner_closed": True,
        "revision_role_value_hashes": {
            p.First: sha256(p.Second.encode()).hexdigest() for p in roles
        },
        "body_chain": body_chain,
        "retained_tail_bytes": len(segment.BulkSlack),
        "retained_tail_sha256": (
            sha256(segment.BulkSlack).hexdigest() if segment.BulkSlack else None
        ),
        "tail_semantic_owner_proven": False,
        "feature_qualified": False,
    }


def replace_field(graph, node, name, value):
    require(name in node.Fields, "negative component field missing")
    updated = replace(
        node,
        Groups=tuple(
            replace(
                group,
                Fields=tuple(
                    replace(field, Value=value) if field.FieldName == name else field
                    for field in group.Fields
                ),
            )
            for group in node.Groups
        ),
    )
    nodes = dict(graph.Nodes)
    nodes[(node.SegmentId, node.ObjectId)] = updated
    return replace(graph, Nodes=nodes)


def negatives(model, graph, actual):
    final = graph.Nodes[(actual["ACT_segment_id"], actual["final_record_id"])]
    body = graph.Nodes[(actual["target_segment_id"], actual["target_object_id"])]
    require(body.ClassName == "Body", "selected negative corpus requires body owners")
    scenarios = [
        (
            "foreign_revision_key",
            replace_field(graph, final, "actIdentifier", "0_18446744073709551615"),
        ),
        (
            "foreign_target_key",
            replace_field(graph, body, "actIdentifier", "0_18446744073709551615"),
        ),
        (
            "foreign_body_uuid",
            replace_field(graph, body, "persistentId", "foreign-body"),
        ),
    ]
    rows = []
    for name, bad in scenarios:
        try:
            resolve_owner(model, bad)
        except ValueError as error:
            rows.append({"case": name, "refused": True, "reason": str(error)})
        else:
            raise ValueError(
                "contradictory actual archive owner graph accepted: " + name
            )
    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Close final typed ACT record owners without assigning any trailing-byte semantics",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[4]
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--native-directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pins", type=Path)
    args = parser.parse_args()
    root, reader, output = (
        args.root.resolve(),
        args.reader_root.resolve(),
        args.output.resolve(),
    )
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external owner output",
    )
    scope_path = Path(__file__).with_name("InputScope.json")
    scope_raw = scope_path.read_bytes()
    scope = json.loads(scope_raw)
    require(len(scope["files"]) == 44, "expected bounded44 owner corpus")
    initial = {
        p.relative_to(reader).as_posix(): digest(p)
        for p in (reader / "src").rglob("*")
        if p.is_file() and p.suffix != ".pyc" and "__pycache__" not in p.parts
    }
    custody_raw = (reader / "SourceCustody.json").read_bytes()
    custody = json.loads(custody_raw)
    require(
        custody["files"] == initial and custody["revision"] == scope["reader_revision"],
        "accepted authored owner source differs",
    )
    admission_path = (
        root
        / "re/CadCampaign20261204/FusionActTail/Admission/Evidence/AdmissionFacts.json"
    )
    require(
        digest(admission_path) == scope["admission_facts_sha256"],
        "independent native measurement admission facts differ",
    )
    admission = json.loads(admission_path.read_bytes())
    require(
        admission["native_research_files_admitted"] == 5
        and admission["act_tail_semantics_qualified"] is False,
        "native research admission boundary differs",
    )
    tools = {p.name: digest(p) for p in Path(__file__).parent.glob("*.py")}
    pinned = json.loads(args.pins.read_bytes()) if args.pins else None
    if pinned:
        require(
            pinned["tools"] == tools
            and pinned["scope_sha256"] == sha256(scope_raw).hexdigest()
            and all(
                initial.get(name) == value
                for name, value in pinned["reader_sources"].items()
            ),
            "accepted owner source/data pins differ",
        )
    sys.path.insert(0, str(reader / "src"))
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph

    rows = []
    by_label = {}
    inputs = {}
    for entry in scope["files"]:
        path = (
            root if entry["location"] == "campaign" else args.native_directory
        ) / entry["file"]
        require(
            path.is_file()
            and not path.is_symlink()
            and path.stat().st_size < 64 * 1024 * 1024,
            "unexpected owner archive",
        )
        raw = path.read_bytes()
        require(sha256(raw).hexdigest() == entry["sha256"], "owner input hash differs")
        inputs[entry["label"]] = {
            "file": entry["file"],
            "location": entry["location"],
            "sha256": entry["sha256"],
        }
        model = ReadDocument(raw)
        try:
            graph = BuildGraph(model)
        except ValueError as error:
            require(
                str(error).startswith("Unknown native Fusion entity class "),
                "unexpected owner graph rejection: " + str(error),
            )
            row = {
                "label": entry["label"],
                "input_sha256": entry["sha256"],
                "record_owner_closed": False,
                "unresolved": str(error),
            }
            rows.append(row)
            by_label[entry["label"]] = row
            continue
        actual = resolve_owner(model, graph)
        again = ReadDocument(raw)
        require(
            actual == resolve_owner(again, BuildGraph(again)),
            "typed record owner repeat differs",
        )
        refusals = (
            negatives(model, graph, actual)
            if entry["location"] == "native-external"
            else []
        )
        row = {
            "label": entry["label"],
            "input_sha256": entry["sha256"],
            "record_owner_closed": True,
            "owner": actual,
            "repeat_identical": True,
            "parsed_archive_contradiction_refusals": refusals,
        }
        rows.append(row)
        by_label[entry["label"]] = row
    pairs = []
    for pair in scope["native_pairs"]:
        before, after = (
            by_label[pair["before"]]["owner"],
            by_label[pair["after"]]["owner"],
        )
        require(
            before["act_identifier"] == after["act_identifier"]
            and before["target_class"] == after["target_class"] == "Body",
            "native owner changed across contrast sequence",
        )
        pairs.append(
            {
                **pair,
                "same_logical_body_owner": True,
                "changed_revision_role_labels": [
                    name
                    for name, value in before["revision_role_value_hashes"].items()
                    if after["revision_role_value_hashes"].get(name) != value
                ],
                "tail_hash_equal": before["retained_tail_sha256"]
                == after["retained_tail_sha256"],
                "no_tail_value_rule_claimed": True,
            }
        )
    used = {
        Path(m.__file__).resolve().relative_to(reader).as_posix()
        for m in list(sys.modules.values())
        if getattr(m, "__file__", None)
        and Path(m.__file__).resolve().is_relative_to(reader / "src")
    }
    used.update(
        name
        for name in initial
        if name.startswith("src/convert/Formats/Fusion/")
        and name.endswith((".json", ".xz"))
    )
    require(
        all(digest(reader / name) == value for name, value in initial.items())
        and (reader / "SourceCustody.json").read_bytes() == custody_raw,
        "frozen owner source changed",
    )
    require(
        scope_path.read_bytes() == scope_raw
        and digest(admission_path) == scope["admission_facts_sha256"],
        "owner scope/admission facts changed",
    )
    require(
        tools == {p.name: digest(p) for p in Path(__file__).parent.glob("*.py")},
        "owner tools changed",
    )
    for entry in scope["files"]:
        require(
            digest(
                (root if entry["location"] == "campaign" else args.native_directory)
                / entry["file"]
            )
            == entry["sha256"],
            "owner archive changed during audit",
        )
    pins = {
        "schema": 1,
        "reader_revision": custody["revision"],
        "reader_archive_sha256": custody["git_archive_sha256"],
        "reader_source_custody_sha256": sha256(custody_raw).hexdigest(),
        "reader_initial_closure_file_count": len(initial),
        "reader_sources": {name: initial[name] for name in sorted(used)},
        "tools": tools,
        "scope_sha256": sha256(scope_raw).hexdigest(),
        "admission_facts_sha256": scope["admission_facts_sha256"],
        "inputs": inputs,
    }
    require(not pinned or pins == pinned, "accepted owner source/data closure differs")
    mapped = [row for row in rows if row["record_owner_closed"]]
    report = {
        "schema": 1,
        "status": "typed ACT record owners mapped; seven explicit graph-class boundaries retained; trailing byte semantics unresolved",
        "cases": rows,
        "native_role_comparisons": pairs,
        "totals": {
            "files": len(rows),
            "typed_record_owner_closed": len(mapped),
            "files_with_unresolved_graph_class": len(rows) - len(mapped),
            "distinct_unresolved_graph_class_guids": len(
                {
                    re.search(r"class ([0-9A-F-]+) in ", row["unresolved"]).group(1)
                    for row in rows
                    if not row["record_owner_closed"]
                }
            ),
            "owner_class_counts": dict(
                Counter(row["owner"]["target_class"] for row in mapped)
            ),
            "body_history_kind_counts": dict(
                Counter(
                    row["owner"]["body_chain"]["history"]["kind"]
                    for row in mapped
                    if row["owner"]["body_chain"]
                )
            ),
            "parsed_archive_contradiction_refusals": sum(
                len(row.get("parsed_archive_contradiction_refusals", []))
                for row in rows
            ),
            "native_calls": 0,
            "raw_CAD_published": False,
            "tail_byte_rules_added": 0,
            "completed_features": 0,
        },
        "source_pins_sha256": sha256(encoded(pins)).hexdigest(),
        "strict_move_edit_qualified": False,
        "tail_semantic_owner_proven": False,
    }
    output.mkdir()
    (output / "Report.json").write_bytes(encoded(report))
    (output / "SourcePins.json").write_bytes(encoded(pins))
    receipt = {
        "report_sha256": digest(output / "Report.json"),
        "source_pins_sha256": report["source_pins_sha256"],
        "tail_semantics_qualified": False,
    }
    (output / "Receipt.json").write_bytes(encoded(receipt))
    print(json.dumps({**receipt, **report["totals"]}))


if __name__ == "__main__":
    main()
