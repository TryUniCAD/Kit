import argparse
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
import sys


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def controls(native):
    centers = []
    rows = []
    for stage in ["healthy_control_before", "healthy_control_after"]:
        control = native[stage]
        require(
            control["compute_all_return"] is True
            and control["native_input"] == native["pins"]["control"],
            "captured control pin/rebuild differs",
        )
        for moment in ["before_recompute", "after_recompute"]:
            value = control[moment]
            require(
                value["body_count"] == 1
                and len(value["bodies"]) == 1
                and value["bodies"][0]["solid"] is True
                and isclose(value["volume_mm3"], 30000, rel_tol=1e-9, abs_tol=1e-6),
                "captured healthy control solid/volume differs",
            )
            require(
                value["feature_tree"]
                and all(
                    row["health"]["state"] == "healthy"
                    and not row["suppressed"]
                    and not row["rolled_back"]
                    for row in value["feature_tree"]
                ),
                "captured control feature health differs",
            )
            center = value["center_of_mass_mm"]
            require(
                len(center) == 3
                and all(type(x) in (float, int) and isfinite(x) for x in center),
                "captured control center invalid",
            )
            centers.append(center)
            rows.append(
                {
                    "stage": stage,
                    "moment": moment,
                    "body_count": value["body_count"],
                    "volume_mm3": value["volume_mm3"],
                    "center_mm": center,
                    "features_healthy": True,
                }
            )
    require(
        all(
            all(
                isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)
                for a, b in zip(center, centers[0], strict=True)
            )
            for center in centers
        ),
        "captured controls have different centers",
    )
    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Provisional ACT-only analysis of five exact native exports; full admission remains failed/pending independent area and pose",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[4]
    )
    parser.add_argument("--reader-root", type=Path, required=True)
    parser.add_argument("--native-directory", type=Path, required=True)
    parser.add_argument("--pins", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, reader, native_dir, output = (
        args.root.resolve(),
        args.reader_root.resolve(),
        args.native_directory.resolve(),
        args.output.resolve(),
    )
    require(
        not output.exists() and not output.is_relative_to(root),
        "choose unused external analysis output",
    )
    initial = {
        path.relative_to(reader).as_posix(): digest(path)
        for path in (reader / "src").rglob("*")
        if path.is_file() and path.suffix != ".pyc" and "__pycache__" not in path.parts
    }
    custody_raw = (reader / "SourceCustody.json").read_bytes()
    custody = json.loads(custody_raw)
    require(
        custody["revision"] == "501af185c4a3a3d8ab0086caa4307baf06a88760"
        and custody["files"] == initial,
        "frozen authored source differs",
    )
    manifest_path = Path(__file__).with_name("InputScope.json")
    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw)
    require(
        len(manifest["files"]) == 6
        and len(manifest["pairs"]) == 5
        and manifest["independent_full_measurement_admitted"] is False,
        "unexpected provisional native scope",
    )
    evidence_pins = {}
    for field in ["capture_report", "capture_receipt", "initial_assessment"]:
        expected = manifest[field]
        path = native_dir / expected["file"]
        require(
            path.is_file()
            and not path.is_symlink()
            and digest(path) == expected["sha256"],
            "native evidence hash differs: " + field,
        )
        evidence_pins[expected["file"]] = expected["sha256"]
    native = json.loads((native_dir / manifest["capture_report"]["file"]).read_bytes())
    receipt = json.loads(
        (native_dir / manifest["capture_receipt"]["file"]).read_bytes()
    )
    assessment = json.loads(
        (native_dir / manifest["initial_assessment"]["file"]).read_bytes()
    )
    require(
        native["status"] == "complete"
        and not native["errors"]
        and len(native["stages"]) == 5
        and native["source_revision"] == manifest["capture_source_revision"]
        and native["script_sha256"] == manifest["script_sha256"]
        and native["process"] == manifest["process"]
        and native["application_build"] == manifest["application_build"],
        "native capture source/process/status differs",
    )
    require(
        receipt["native_capture_complete"] is True
        and receipt["report_sha256"] == manifest["capture_report"]["sha256"]
        and receipt["script_sha256"] == manifest["script_sha256"]
        and receipt["strict_decode_qualified"] is False,
        "native capture receipt differs",
    )
    require(
        assessment["status"] == "failed"
        and assessment["errors"] == ["KeyError('surface_area_mm2')"],
        "initial admission failure must remain exact",
    )
    require(
        native["pins"] == manifest["pins"]
        and native["pins"]["control"]["sha256"]
        == "09980af5a2c9e03e0fc9246ed0b20e796c8f5574c8838d255c85bdd08ea1aa9c",
        "native source/control pins differ",
    )
    require(
        native["process"]["pid"] == 29584
        and native["process"]["desktop_actor_verified"] is True
        and native["process"]["session_id"] == 4
        and native["process"]["executable_name"] == "Fusion360.exe",
        "unexpected root-owned native process identity",
    )
    control_rows = controls(native)
    observations = [
        {
            "id": row["id"],
            "document_name": row["document_name"],
            "root_component_name": row["root_component_name"],
            "parameter": row["parameter"],
            "native_volume_mm3": row["observed"]["volume_mm3"],
            "native_center_mm": row["observed"]["center_of_mass_mm"],
        }
        for row in native["stages"]
    ]
    require(
        observations == manifest["public_observations"],
        "public native names/current parameter facts differ",
    )
    source_module = Path(__file__).parent.parent / "AuditAct.py"
    shared = {
        source_module.relative_to(root).as_posix(): digest(source_module),
        "re/CadCampaign20261204/FusionActTail/Evidence/SourcePins.json": digest(
            root / "re/CadCampaign20261204/FusionActTail/Evidence/SourcePins.json"
        ),
        "re/CadCampaign20261204/FusionActTail/WindowsRepair/CaptureContrastWindows.py": digest(
            root
            / "re/CadCampaign20261204/FusionActTail/WindowsRepair/CaptureContrastWindows.py"
        ),
    }
    require(
        shared[
            "re/CadCampaign20261204/FusionActTail/WindowsRepair/CaptureContrastWindows.py"
        ]
        == native["script_sha256"],
        "native script hash differs from sealed repair",
    )
    tools = {path.name: digest(path) for path in Path(__file__).parent.glob("*.py")}
    pinned = json.loads(args.pins.read_bytes()) if args.pins else None
    if pinned:
        require(
            pinned["tools"] == tools
            and pinned["shared_tools"] == shared
            and pinned["manifest_sha256"] == sha256(manifest_raw).hexdigest(),
            "analysis/source facts differ from pins",
        )
        require(
            all(
                initial.get(name) == value
                for name, value in pinned["reader_sources"].items()
            ),
            "reader source hashes differ",
        )
    sys.path[:0] = [str(reader / "src"), str(source_module.parent)]
    from AuditAct import audit, test_hypotheses
    from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
    from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph

    rows = {}
    raws = {}
    input_pins = {}
    for case in manifest["files"]:
        path = (root if case["location"] == "campaign" else native_dir) / case["file"]
        require(
            not path.is_symlink()
            and path.is_file()
            and path.stat().st_size < 64 * 1024 * 1024,
            "unexpected native input",
        )
        raw = path.read_bytes()
        require(
            sha256(raw).hexdigest() == case["sha256"], "native archive hash differs"
        )
        actual = audit(raw)
        require(encoded(actual) == encoded(audit(raw)), "ACT repeat differs")
        raws[case["id"]] = raw
        input_pins[case["id"]] = {
            "file": case["file"],
            "sha256": case["sha256"],
            "location": case["location"],
        }
        public = next((x for x in observations if x["id"] == case["id"]), None)
        pose_owner = None
        if public is not None:
            model = ReadDocument(raw)
            graph = BuildGraph(model)
            owner = graph.OneClass("ACTComponent", actual["segment_id"])
            component = graph.OneClass("FusionComponent")
            require(
                graph.Resolve(owner.Fields["designComponent"], owner.SegmentId)
                == component
                and owner.Fields["name"] == public["root_component_name"],
                "saved ACT name does not bind unique source component and native root name",
            )
            require(
                (
                    model.Asset.AssetId == model.ContainerAsset.AssetId
                    if hasattr(model, "ContainerAsset")
                    else True
                ),
                "unexpected asset ownership",
            )
            stage = next(x for x in native["stages"] if x["id"] == case["id"])
            require(
                stage["archive"]["sha256"] == case["sha256"]
                and stage["archive"]["file"] == case["native_archive_file"],
                "native export association differs",
            )
            require(
                stage["observed"]["body_count"] == 1
                and stage["observed"]["design_type"] == "parametric"
                and all(
                    x["health"]["state"] == "healthy"
                    and not x["suppressed"]
                    and not x["rolled_back"]
                    for x in stage["observed"]["feature_tree"]
                ),
                "captured native Move health differs",
            )
            require(
                "surface_area_mm2" not in stage["observed"],
                "initial missing-area assessment no longer describes this report",
            )
            pose_owner = {
                "ACT_segment_id": owner.SegmentId,
                "ACT_component_id": owner.ObjectId,
                "design_component_segment_id": component.SegmentId,
                "design_component_id": component.ObjectId,
                "source_component_name": owner.Fields["name"],
                "public_root_component_name_equal": True,
            }
        rows[case["id"]] = {
            "id": case["id"],
            "input_sha256": case["sha256"],
            "ACT": actual,
            "public_native_observation": public,
            "component_name_ownership": pose_owner,
            "repeat_identical": True,
            "independent_area_pose_admission": "pending; original failed assessment preserved",
        }
    comparisons = [
        {
            **pair,
            **test_hypotheses(
                raws[pair["before"]],
                raws[pair["after"]],
                rows[pair["before"]]["ACT"],
                rows[pair["after"]]["ACT"],
            ),
        }
        for pair in manifest["pairs"]
    ]
    used = {
        Path(module.__file__).resolve().relative_to(reader).as_posix()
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
    require(
        initial
        == {
            path.relative_to(reader).as_posix(): digest(path)
            for path in (reader / "src").rglob("*")
            if path.is_file()
            and path.suffix != ".pyc"
            and "__pycache__" not in path.parts
        },
        "frozen source changed during analysis",
    )
    require(
        (reader / "SourceCustody.json").read_bytes() == custody_raw
        and manifest_path.read_bytes() == manifest_raw,
        "custody/manifest changed during analysis",
    )
    require(
        all(digest(root / name) == value for name, value in shared.items()),
        "shared analysis source changed",
    )
    require(
        all(
            digest(native_dir / name) == value for name, value in evidence_pins.items()
        ),
        "native evidence changed",
    )
    require(
        tools
        == {path.name: digest(path) for path in Path(__file__).parent.glob("*.py")},
        "analysis tools changed",
    )
    for case in manifest["files"]:
        require(
            digest(
                (root if case["location"] == "campaign" else native_dir) / case["file"]
            )
            == case["sha256"],
            "native original/export changed",
        )
    pins = {
        "schema": 1,
        "reader_revision": custody["revision"],
        "reader_source_custody_sha256": sha256(custody_raw).hexdigest(),
        "reader_initial_closure_file_count": len(initial),
        "reader_sources": {name: initial[name] for name in sorted(used)},
        "tools": tools,
        "shared_tools": shared,
        "manifest_sha256": sha256(manifest_raw).hexdigest(),
        "native_evidence": evidence_pins,
        "inputs": input_pins,
    }
    require(
        not pinned or pinned == pins, "accepted provisional source/data closure differs"
    )
    report = {
        "schema": 1,
        "status": "provisional ACT-only evidence; independent area/pose admission pending",
        "initial_assessment": assessment,
        "native_capture_report_sha256": manifest["capture_report"]["sha256"],
        "native_capture_status": native["status"],
        "root_native_process": native["process"],
        "source_revision": native["source_revision"],
        "capture_script_sha256": native["script_sha256"],
        "native_source_and_control_pins": native["pins"],
        "healthy_control_observation_checks": control_rows,
        "public_native_observations": observations,
        "cases": list(rows.values()),
        "paired_hypotheses": comparisons,
        "totals": {
            "files_read": len(rows),
            "new_native_exports": 5,
            "ACT_records": sum(x["ACT"]["record_count"] for x in rows.values()),
            "cumulative_capacity_matches_with_all_width_guards": sum(
                x["cumulative_capacity_length_hypothesis_matches_with_width_guards"]
                for x in comparisons
            ),
            "nonempty_suffix_replay_matches": sum(
                x["suffix_comparison_is_nonempty"]
                and x["exact_current_tail_equals_prior_bulk_suffix"]
                for x in comparisons
            ),
            "comparisons": len(comparisons),
            "native_calls_by_child": 0,
            "raw_CAD_published": 0,
            "fully_admitted_new_corpus_files": 0,
            "semantic_tail_rules_added": 0,
            "completed_features": 0,
        },
        "source_pins_sha256": sha256(encoded(pins)).hexdigest(),
        "strict_move_edit_qualified": False,
        "tail_semantic_owner_proven": False,
        "raw_tail_bytes_published": False,
    }
    output.mkdir()
    (output / "SourcePins.json").write_bytes(encoded(pins))
    (output / "Report.json").write_bytes(encoded(report))
    receipt = {
        "report_sha256": digest(output / "Report.json"),
        "source_pins_sha256": report["source_pins_sha256"],
        "provisional": True,
        "full_native_admission": False,
        "strict_move_edit_qualified": False,
    }
    (output / "Receipt.json").write_bytes(encoded(receipt))
    print(json.dumps({**receipt, **report["totals"]}))


if __name__ == "__main__":
    main()
