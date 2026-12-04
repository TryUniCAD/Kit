import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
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


def main():
    parser = argparse.ArgumentParser(
        description="Audit exact ACT frame/member/index boundaries and two explicit tail hypotheses across39 immutable recorded inputs",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[3]
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--pins", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, reader, output = (
        args.root.resolve(),
        args.reader_root.resolve(),
        args.output.resolve(),
    )
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external evidence directory",
    )
    initial = {
        str(path.relative_to(reader)): digest(path)
        for path in (reader / "src").rglob("*")
        if path.is_file() and path.suffix != ".pyc" and "__pycache__" not in path.parts
    }
    custody_path = reader / "SourceCustody.json"
    custody_raw = custody_path.read_bytes()
    custody = json.loads(custody_raw)
    require(
        custody["revision"] == "501af185c4a3a3d8ab0086caa4307baf06a88760"
        and custody["files"] == initial,
        "frozen authored source differs from accepted custody",
    )
    facts = [
        "re/CadCampaign20261204/FusionActTail/InputScope.json",
        "re/CadCampaign20261204/FusionAttributes/TypedCodec/InputScope.json",
        "re/CadCampaign20261204/FusionAttributes/TypedCodec/VerificationReport.json",
        "re/CadCampaign20261204/FusionNative/PhaseVerification.json",
        "re/CadCampaign20261204/FusionNative/PatternMoveVerification.json",
        "re/Fusion/Reconstruction/ActSlack/SlackCensus.json",
        "re/Fusion/Reconstruction/ActSlack/Saves.json",
        "re/Fusion/LocalOracle/ActSlack/Probe.json",
        "re/Fusion/LocalOracle/Reflection/Schema.json",
        "re/Fusion/LocalOracle/Authored/ParameterBrowserAccepted.json",
        "re/Fusion/LocalOracle/Authored/ParameterAcceptance.json",
        "re/Fusion/LocalOracle/Authored/ProductionParameterAcceptance.json",
        "re/Fusion/LocalOracle/PublicAdapter/NativeAcceptance.json",
    ]
    truths = {name: digest(root / name) for name in facts}
    scope = json.loads((root / facts[0]).read_bytes())
    require(
        scope["schema"] == 1
        and len(scope["files"]) == 39
        and len({row["file"] for row in scope["files"]}) == 39
        and len(scope["pairs"]) == 14,
        "expected bounded39 input/14 pair ACT scope",
    )
    tools = {path.name: digest(path) for path in Path(__file__).parent.glob("*.py")}
    pinned = json.loads(args.pins.read_bytes()) if args.pins else None
    if pinned:
        require(
            pinned["tools"] == tools, "research tool hashes differ from accepted pins"
        )
        require(
            all(
                initial.get(name) == value
                for name, value in pinned["reader_sources"].items()
            ),
            "reader source hashes differ from accepted pins",
        )
        require(
            pinned["truths"] == truths,
            "native ground truth hashes differ from accepted pins",
        )
    sys.path.insert(0, str(reader / "src"))
    from AuditAct import audit, test_hypotheses

    rows = {}
    inputs = {}
    for case in scope["files"]:
        path = root / case["file"]
        require(
            not path.is_symlink() and path.resolve().is_relative_to(root / "re"),
            "unexpected ACT input path",
        )
        require(
            path.stat().st_size < 64 * 1024 * 1024, "native input exceeds byte limit"
        )
        raw = path.read_bytes()
        require(
            len(raw) < 64 * 1024 * 1024 and sha256(raw).hexdigest() == case["sha256"],
            "native input hash differs",
        )
        actual = audit(raw)
        require(encoded(actual) == encoded(audit(raw)), "ACT repeat audit differs")
        rows[case["file"]] = {
            "path": case["file"],
            "sha256": case["sha256"],
            "scope": case["scope"],
            "audit": actual,
            "repeat_identical": True,
        }
        inputs[case["file"]] = case["sha256"]
    comparisons = []
    for pair in scope["pairs"]:
        require(
            pair["before"] in rows
            and pair["after"] in rows
            and pair["evidence"] in truths,
            "pair has missing pinned source/provenance",
        )
        actual = test_hypotheses(
            (root / pair["before"]).read_bytes(),
            (root / pair["after"]).read_bytes(),
            rows[pair["before"]]["audit"],
            rows[pair["after"]]["audit"],
        )
        comparisons.append({**pair, **actual})
    reflection = json.loads(
        (root / "re/Fusion/LocalOracle/Reflection/Schema.json").read_bytes()
    )
    selected = {
        "ABC8C0E3-50FB-4E8C-AFF3-116759A36073",
        "19E286C3-1C58-4F13-8050-3F00EC2F1562",
        "D956D02C-2806-4E57-8B2E-EFA323A5C2B8",
    }
    reflected = []
    for value in reflection["metatypes"]:
        if value.get("identifier", "").upper() not in selected:
            continue
        reflected.append(
            {
                "name": value["name"],
                "identifier": value["identifier"],
                "base_identifier": value["base_identifier"],
                "version": value["version"],
                "member_sets": [
                    {
                        "relation": group["relation"],
                        "metatype_identifier": group["metatype_identifier"],
                        "initialized": group["initialized"],
                        "members": (
                            None
                            if group["members"] is None
                            else [
                                {
                                    "name": member["name"],
                                    "option_mask": member["option_mask"],
                                    "metatype": member["metatype"]["name"],
                                }
                                for member in group["members"]
                            ]
                        ),
                    }
                    for group in value["member_sets"]
                ],
            }
        )
    require(len(reflected) == 3, "recorded ACT reflection scope differs")
    used = {
        str(Path(module.__file__).resolve().relative_to(reader))
        for module in list(sys.modules.values())
        if getattr(module, "__file__", None)
        and Path(module.__file__).resolve().is_relative_to(reader / "src")
    }
    used.update(
        name
        for name in initial
        if name.startswith("src/convert/Formats/Fusion/")
        and name.endswith((".json", ".xz"))
    )
    source_pins = {name: initial[name] for name in sorted(used)}
    require(
        initial
        == {
            str(path.relative_to(reader)): digest(path)
            for path in (reader / "src").rglob("*")
            if path.is_file()
            and path.suffix != ".pyc"
            and "__pycache__" not in path.parts
        },
        "frozen source changed during ACT audit",
    )
    require(
        custody_path.read_bytes() == custody_raw,
        "authored source custody changed during audit",
    )
    require(
        all(digest(root / name) == value for name, value in truths.items()),
        "native ground truth changed during audit",
    )
    require(
        all(digest(root / name) == value for name, value in inputs.items()),
        "native input changed during audit",
    )
    require(
        tools
        == {path.name: digest(path) for path in Path(__file__).parent.glob("*.py")},
        "research tool changed during audit",
    )
    pins = {
        "schema": 1,
        "reader_revision": custody["revision"],
        "reader_archive_sha256": custody["git_archive_sha256"],
        "reader_source_custody_sha256": sha256(custody_raw).hexdigest(),
        "reader_initial_closure_file_count": len(initial),
        "reader_sources": source_pins,
        "tools": tools,
        "truths": truths,
        "inputs": inputs,
    }
    require(not pinned or pinned == pins, "accepted source closure or data pins differ")
    report = {
        "schema": 1,
        "status": "ACT_cursor_and_index_audit_complete; tail_semantic_owner_unresolved",
        "source_pins_sha256": sha256(encoded(pins)).hexdigest(),
        "cases": list(rows.values()),
        "paired_hypotheses": comparisons,
        "reflected_metadata": reflected,
        "totals": {
            "files": len(rows),
            "repeat_identical": len(rows),
            "ACT_records": sum(row["audit"]["record_count"] for row in rows.values()),
            "final_tail_bytes": sum(
                row["audit"]["final_tail_bytes"] for row in rows.values()
            ),
            "tail_length_histogram": dict(
                Counter(row["audit"]["final_tail_bytes"] for row in rows.values())
            ),
            "source_related_pairs": len(comparisons),
            "name_only_length_formula_matches": sum(
                row["name_only_tail_length_hypothesis_matches"] for row in comparisons
            ),
            "cumulative_capacity_length_matches_with_all_width_guards": sum(
                row["cumulative_capacity_length_hypothesis_matches_with_width_guards"]
                for row in comparisons
            ),
            "nonempty_prior_suffix_comparisons": sum(
                row["suffix_comparison_is_nonempty"] for row in comparisons
            ),
            "nonempty_prior_suffix_equalities": sum(
                row["exact_current_tail_equals_prior_bulk_suffix"]
                and row["suffix_comparison_is_nonempty"]
                for row in comparisons
            ),
            "native_calls": 0,
            "semantic_tail_rules_added": 0,
            "completed_features": 0,
        },
        "raw_tail_bytes_published": False,
        "production_changes": False,
        "strict_move_edit_qualified": False,
        "unresolved": [
            "semantic owner and permitted domain of every retained ACT tail byte",
            "why storage lengths persist while tail bytes differ from source-related prior suffixes",
            "generative non-donor emission of tail bytes",
            "same-family native generated acceptance",
        ],
        "native_contrast": "prepared separately in NativeContrastPlan.md/CaptureContrast.py; not executed by this child",
    }
    output.mkdir()
    (output / "SourcePins.json").write_bytes(encoded(pins))
    (output / "Report.json").write_bytes(encoded(report))
    receipt = {
        "report_sha256": digest(output / "Report.json"),
        "source_pins_sha256": report["source_pins_sha256"],
        "tail_semantic_owner_proven": False,
        "strict_move_edit_qualified": False,
        "native_calls": 0,
    }
    (output / "Receipt.json").write_bytes(encoded(receipt))
    print(json.dumps({**receipt, **report["totals"]}))


if __name__ == "__main__":
    main()
