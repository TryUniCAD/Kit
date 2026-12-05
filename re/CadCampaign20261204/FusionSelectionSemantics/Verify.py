import argparse
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


def encoded(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def replace_field(graph, node, name, value):
    replacement = replace(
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
    nodes[(node.SegmentId, node.ObjectId)] = replacement
    return replace(graph, Nodes=nodes)


def negative_checks(model, graph, kind, resolve):
    feature = graph.OneClass(kind)
    selected = graph.Resolve(feature.Fields["targetDataRefs"].Items[0])
    brep = graph.Resolve(selected.Fields["dataRefs"].Items[0])
    recipe_node = graph.Resolve(brep.Fields["rRecipe"])
    optional = recipe_node.Fields["m_Recipe"]
    recipe = optional.Value
    body = graph.Resolve(brep.Fields["refBodies"].Items[0])
    from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries

    scenarios = [
        (
            "post_feature_state_as_input",
            replace_field(graph, feature, "startModelHS", feature.Fields["endModelHS"]),
        ),
        (
            "foreign_body_identity",
            replace_field(graph, body, "bodyUuid", "foreign-body"),
        ),
        (
            "foreign_recipe_tag_operation",
            replace_field(
                graph,
                recipe_node,
                "m_Recipe",
                replace(
                    optional,
                    Value=replace(
                        recipe,
                        Tags=tuple(
                            tuple(
                                replace(tag, OperationIds=(2147483647,))
                                for tag in group
                            )
                            for group in recipe.Tags
                        ),
                    ),
                ),
            ),
        ),
        (
            "lightweight_recipe_tag_branch",
            replace_field(
                graph,
                recipe_node,
                "m_Recipe",
                replace(optional, Value=replace(recipe, LwdTags=recipe.Tags)),
            ),
        ),
        (
            "duplicate_selection_reference",
            replace_field(
                graph,
                feature,
                "targetDataRefs",
                ValueSeries((feature.Fields["targetDataRefs"].Items[0],) * 2),
            ),
        ),
    ]
    scope = brep.Fields["rScope"]
    scope_value = scope.Value
    bad_scope = replace(
        scope,
        Value=replace(
            scope_value,
            Groups=tuple(
                replace(
                    group,
                    Fields=tuple(
                        (
                            replace(field, Value="foreign-component")
                            if field.FieldName == "scopeEntityIdentifier"
                            else field
                        )
                        for field in group.Fields
                    ),
                )
                for group in scope_value.Groups
            ),
        ),
    )
    scenarios.append(
        ("foreign_component_scope", replace_field(graph, brep, "rScope", bad_scope))
    )
    if kind == "DcChamferFeature":
        payload = replace(
            recipe.Payload, AdjacentVertices=(recipe.Payload.AdjacentVertices[0],) * 2
        )
        scenarios.append(
            (
                "duplicate_adjacency_endpoint",
                replace_field(
                    graph,
                    recipe_node,
                    "m_Recipe",
                    replace(optional, Value=replace(recipe, Payload=payload)),
                ),
            )
        )
    else:
        payload = replace(recipe.Payload, Edges=(recipe.Payload.Edges[0],) * 4)
        scenarios.append(
            (
                "duplicate_bounded_perimeter",
                replace_field(
                    graph,
                    recipe_node,
                    "m_Recipe",
                    replace(optional, Value=replace(recipe, Payload=payload)),
                ),
            )
        )
    results = []
    for name, bad_graph in scenarios:
        try:
            resolve(model, bad_graph, kind)
        except ValueError as error:
            results.append({"case": name, "refused": True, "reason": str(error)})
        else:
            raise ValueError(
                "negative parsed-document integration unexpectedly accepted " + name
            )
    from convert.Formats.Fusion.BrepCodec.Journal.Attributes.TagAttrib import TagAttrib
    from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
    from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import (
        MakeLiveTable,
    )

    history = model.Bodies[0].History
    table = MakeLiveTable(history, feature.Fields["startModelHS"])
    face_tags = [
        (slot, node)
        for slot, node in enumerate(table.Entities)
        if isinstance(node, TagAttrib)
        and isinstance(table.Entities[node.Links.OwnerRef], FaceNode)
        and table.SlotMap[slot] == slot
    ]
    require(len(face_tags) >= 2, "native integration requires distinct typed face tags")
    slot, tag = face_tags[0]
    record = table.Records[slot]
    entities = list(history.Entities)
    entities[record] = replace(tag, Links=replace(tag.Links, OwnerRef=0))
    bad_owner = replace(history, Entities=tuple(entities))
    entities = list(history.Entities)
    entities[record] = replace(tag, Groups=face_tags[1][1].Groups)
    duplicate_tag = replace(history, Entities=tuple(entities))
    states = list(history.States)
    state_index = next(
        i for i, state in enumerate(states) if state.Boards and state.Boards[0].Changes
    )
    state = states[state_index]
    board = state.Boards[0]
    changes = list(board.Changes)
    changes[0] = replace(changes[0], NewRef=changes[0].OldRef)
    states[state_index] = replace(
        state, Boards=(replace(board, Changes=tuple(changes)), *state.Boards[1:])
    )
    reflexive = replace(history, States=tuple(states))
    for name, bad_history in [
        ("foreign_journal_attribute_owner", bad_owner),
        ("ambiguous_journal_face_tag", duplicate_tag),
        ("reflexive_revision_alias_bulletin", reflexive),
    ]:
        bad_model = replace(
            model,
            Bodies=(replace(model.Bodies[0], History=bad_history), *model.Bodies[1:]),
        )
        try:
            resolve(bad_model, graph, kind)
        except ValueError as error:
            results.append({"case": name, "refused": True, "reason": str(error)})
        else:
            raise ValueError(
                "negative parsed-journal integration unexpectedly accepted " + name
            )
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Resolve owned pre-feature Fusion selections and compare independent native readbacks"
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[3]
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pins", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    reader = args.reader_root.resolve()
    output = args.output.resolve()
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external evidence directory",
    )
    sources = {
        str(path.relative_to(reader)): sha256(path.read_bytes()).hexdigest()
        for path in (reader / "src").rglob("*")
        if path.is_file() and path.suffix in (".py", ".json", ".xz")
    }
    tools = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in Path(__file__).parent.glob("*.py")
    }
    truth_paths = [
        root / "re/CadCampaign20261204/FusionOperations/GroundTruth.json",
        root / "re/CadCampaign20261204/FusionSemantics/GroundTruth.json",
    ]
    truths = [(path, path.read_bytes()) for path in truth_paths]
    cases = []
    for path, raw in truths:
        data = json.loads(raw)
        for case in data["cases"]:
            if case["recipe"] in ("offset-face", "chamfer-distance-distance"):
                cases.append(
                    {
                        **case,
                        "truth_path": str(path.relative_to(root)),
                        "truth_sha256": sha256(raw).hexdigest(),
                        "native_reports": data["native_reports"],
                    }
                )
    require(
        len(cases) == 5 and len({case["path"] for case in cases}) == 5,
        "expected exactly five owned native selection files",
    )
    pinned = json.loads(args.pins.read_bytes()) if args.pins else None
    if pinned:
        require(
            pinned["tools"] == tools, "research tool hashes differ from accepted pins"
        )
        require(
            all(
                sources.get(name) == value
                for name, value in pinned["reader_sources"].items()
            ),
            "reader source hashes differ from accepted pins",
        )
        require(
            pinned["truths"]
            == {
                str(path.relative_to(root)): sha256(raw).hexdigest()
                for path, raw in truths
            },
            "native ground truth hashes differ from accepted pins",
        )
    sys.path.insert(0, str(reader / "src"))
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
    from ResolveSelection import resolve, compare_native

    results = []
    input_pins = {}
    for case in cases:
        path = root / case["path"]
        require(
            not path.is_symlink()
            and path.resolve().is_relative_to(
                root / "re/CadCampaign20261204/FusionNative/Inputs"
            ),
            "unexpected native input location",
        )
        raw = path.read_bytes()
        require(
            len(raw) < 64 * 1024 * 1024 and sha256(raw).hexdigest() == case["sha256"],
            "native input hash differs",
        )
        input_pins[case["path"]] = case["sha256"]
        kind = (
            "DcOffsetFacesFeature"
            if case["recipe"] == "offset-face"
            else "DcChamferFeature"
        )
        model = ReadDocument(raw)
        graph = BuildGraph(model)
        actual = resolve(model, graph, kind)
        again_model = ReadDocument(raw)
        require(
            encoded(actual)
            == encoded(resolve(again_model, BuildGraph(again_model), kind)),
            "selection repeat decode differs",
        )
        comparisons = compare_native(actual, case["definition"])
        negatives = negative_checks(model, graph, kind, resolve)
        results.append(
            {
                "path": case["path"],
                "sha256": case["sha256"],
                "recipe_scope": case["recipe"],
                "native_truth_path": case["truth_path"],
                "native_truth_sha256": case["truth_sha256"],
                "native_reports": case["native_reports"],
                "selection": actual,
                "native_comparisons": comparisons,
                "repeat_decode_identical": True,
                "parsed_document_integration_refusals": negatives,
            }
        )
    used = {
        str(Path(module.__file__).resolve().relative_to(reader))
        for module in list(sys.modules.values())
        if getattr(module, "__file__", None)
        and Path(module.__file__).resolve().is_relative_to(reader / "src")
    }
    used.update(
        name
        for name in sources
        if name.startswith("src/convert/Formats/Fusion/")
        and name.endswith((".json", ".xz"))
    )
    reader_pins = {name: sources[name] for name in sorted(used)}
    require(
        all(
            (reader / name).is_file()
            and sha256((reader / name).read_bytes()).hexdigest() == value
            for name, value in reader_pins.items()
        ),
        "reader source changed during decode",
    )
    require(
        all(
            sha256((root / name).read_bytes()).hexdigest() == value
            for name, value in input_pins.items()
        ),
        "input changed during decode",
    )
    require(
        all(path.read_bytes() == raw for path, raw in truths),
        "native ground truth changed during decode",
    )
    require(
        tools
        == {
            path.name: sha256(path.read_bytes()).hexdigest()
            for path in Path(__file__).parent.glob("*.py")
        },
        "research tool changed during decode",
    )
    pins = {
        "schema": 1,
        "reader_sources": reader_pins,
        "tools": tools,
        "truths": {
            str(path.relative_to(root)): sha256(raw).hexdigest() for path, raw in truths
        },
        "inputs": input_pins,
    }
    if pinned:
        require(pins == pinned, "accepted source closure or data pins differ")
    report = {
        "schema": 1,
        "status": "selection_topology_mapped_and_native_compared; feature_semantics_unqualified",
        "observed_repository_revision": subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
        ).strip(),
        "reader_source_custody": "frozen independently pinned source; observed repository HEAD is context, not a byte-equivalence claim",
        "cases": results,
        "totals": {
            "files": len(results),
            "selection_scopes": 2,
            "repeat_decodes_identical": len(results),
            "native_checks": sum(
                row["native_comparisons"]["native_checks"] for row in results
            ),
            "parsed_document_refusals": sum(
                len(row["parsed_document_integration_refusals"]) for row in results
            ),
            "native_calls": 0,
            "fully_decoded_features": 0,
        },
        "source_pins_sha256": sha256(encoded(pins)).hexdigest(),
    }
    output.mkdir()
    (output / "SourcePins.json").write_bytes(encoded(pins))
    payload = encoded(report)
    (output / "Report.json").write_bytes(payload)
    (output / "Receipt.json").write_bytes(
        encoded(
            {
                "report_sha256": sha256(payload).hexdigest(),
                "source_pins_sha256": report["source_pins_sha256"],
                "tools": tools,
                "strict_qualified": False,
            }
        )
    )
    print(
        json.dumps(
            {
                "report_sha256": sha256(payload).hexdigest(),
                "source_pins_sha256": report["source_pins_sha256"],
                **report["totals"],
            }
        )
    )


if __name__ == "__main__":
    main()
