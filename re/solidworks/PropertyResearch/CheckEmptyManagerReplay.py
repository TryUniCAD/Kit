import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryFile
from uuid import uuid4


def native_volume(tree, image):
    manifest = [[path.relative_to(tree).as_posix(), hashlib.sha256(path.read_bytes()).hexdigest()]
        for path in sorted(tree.rglob("*"), key=lambda path: path.relative_to(tree).as_posix()) if path.is_file()]
    expected = hashlib.sha256(json.dumps(manifest, separators=(",", ":")).encode()).hexdigest()
    name = "kit-property-replay-" + uuid4().hex
    subprocess.run(["docker", "volume", "create", name], check=True, capture_output=True, timeout=30)
    with TemporaryFile() as archive:
        with tarfile.open(fileobj=archive, mode="w") as output:
            for directory in ("src", "Cli"):
                output.add(tree / directory, arcname=directory)
        archive.seek(0)
        script = "import sys,tarfile; tarfile.open(fileobj=sys.stdin.buffer,mode='r|').extractall('/staging',filter='data')"
        subprocess.run(["docker", "run", "--rm", "-i", "--pull=never", "--network=none", "--read-only",
            "--cap-drop=ALL", "--security-opt=no-new-privileges", "--volume", name + ":/staging",
            "--entrypoint", "python", image, "-c", script], stdin=archive, check=True, capture_output=True, timeout=300)
    script = ("import pathlib,hashlib,json; root=pathlib.Path('/staging'); "
        "rows=[[p.relative_to(root).as_posix(),hashlib.sha256(p.read_bytes()).hexdigest()] "
        "for p in sorted(root.rglob('*'),key=lambda p:p.relative_to(root).as_posix()) if p.is_file()]; "
        "print(hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest())")
    actual = subprocess.check_output(["docker", "run", "--rm", "--pull=never", "--network=none", "--read-only",
        "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=65534:65534", "--volume", name + ":/staging:ro",
        "--entrypoint", "python", image, "-c", script], timeout=120).decode().strip()
    assert actual == expected, "native volume source copy differs from pinned snapshot"
    return Path(name), expected


def normalized(document):
    result = copy.deepcopy(document)
    for key in (
        "solidworks.part_text_properties", "solidworks_source_semantic_sha256",
        "document_summary", "custom_properties",
    ):
        result.get("metadata", {}).pop(key, None)
    diagnostics = result.get("diagnostics", {})
    if isinstance(diagnostics, dict) and "$tuple" in diagnostics:
        diagnostics["$tuple"] = [row for row in diagnostics["$tuple"]
            if row.get("code") != "solidworks.part_text_properties_unavailable"]
    configurations = result.get("configurations", {})
    for row in configurations.get("$tuple", ()):
        row.get("attributes", {}).pop("custom_properties", None)
    return result


def main():
    parser = argparse.ArgumentParser()
    for name in ("runtime", "candidate", "intake", "guard", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--native-volumes", action="store_true")
    args = parser.parse_args()
    base = "81742db6f3a67087ad644d4d8f45a11f25377812"
    assert subprocess.check_output(["git", "-C", str(args.runtime), "rev-parse", "HEAD"]).decode().strip() == base
    sys.path[:0] = [str(args.runtime / "re/automation"), str(args.runtime / "src")]
    from CatalogueReplay import capture_inputs, choose_cases
    from CodecPatch import snapshot
    from GapRepair.BatchProbe import batch_probe
    from GapRepair.CatalogueBinding import validate_catalogue
    from GapRepair.Groups import witnesses
    from Investigator.Storage import digest
    from ReaderEvidence import reader_evidence

    receipt = json.loads(args.guard.read_bytes())
    assert digest(receipt) == args.guard.stem, "guard receipt digest differs"
    assert receipt["public"]["reader_revision"] == base, "guard reader pin differs"
    assert any(row["guard"] == "property_qualified_empty_graph" for row in receipt["public"]["observations"]), "qualified empty guard is absent"
    withheld = set(receipt["operator_excluded_cases"]) | set(receipt["cohort_withheld_cases"])
    assert len(withheld) == receipt["public"]["withheld_cases"] == 8, "withheld roster differs"
    intake = json.loads(args.intake.read_bytes())
    descriptor = intake["catalogue"]
    report, plan = validate_catalogue(descriptor)
    group_pin = intake["pending"][0]
    group_bytes = Path(group_pin["group"]).read_bytes()
    assert hashlib.sha256(group_bytes).hexdigest() == group_pin["group_sha256"], "discovery group digest differs"
    group = json.loads(group_bytes)
    discovery = {receipt["selected_case"]}
    assert not withheld & discovery, "discovery group overlaps reserved controls"
    selected = discovery | withheld
    eligible = {identity for identity in selected
        if report["samples"].get(identity, {}).get("native_verified") is True}
    unavailable = withheld - eligible
    assert discovery <= eligible, "disclosed guard case lacks native qualification"
    cases = choose_cases(report, sorted(eligible))
    assert all(plan["samples"][case[0]]["case"]["recipe"] != "P05" for case in cases)
    args.output.mkdir()
    tree = args.output / "Candidate"
    tree.mkdir()
    snapshot(tree, base)
    paths = (
        "Archive/Properties/ReadPropManager.py",
        "Archive/Properties/CheckEmptyProps.py",
        "Core/Properties/KeepEmptyProps.py", "Core/Properties/WithPartProps.py",
    )
    source_hashes = {}
    for path in paths:
        relative = "src/convert/adapters/solidworks/" + path
        content = (args.candidate / relative).read_bytes()
        (tree / relative).write_bytes(content)
        source_hashes[relative] = hashlib.sha256(content).hexdigest()
    probe = args.runtime / "re/automation/GapRepair/ReadSaved.py"
    totals = {name: {"cases": 0, "archives": 0, "guard_resolved": 0,
        "unchanged_other_documents": 0, "native_matches": 0} for name in ("discovery", "withheld")}
    source_pins = []
    baseline_tree = args.runtime
    volume_proof = None
    if args.native_volumes:
        baseline_tree = args.output / "Baseline"
        baseline_tree.mkdir()
        snapshot(baseline_tree, base)
        baseline_tree, original_digest = native_volume(baseline_tree, args.image)
        tree, candidate_digest = native_volume(tree, args.image)
        volume_proof = {"baseline_sources_sha256": original_digest, "candidate_sources_sha256": candidate_digest,
            "exact_source_copies": True, "worker_timeout_unchanged": True}
    with batch_probe(baseline_tree, args.image, probe) as before_read, batch_probe(tree, args.image, probe) as after_read:
        for case in cases:
            category = "withheld" if case[0] in withheld else "discovery"
            totals[category]["cases"] += 1
            _, pins, role, sources, bounds, _, _ = capture_inputs(case, Path(descriptor["store"]))
            for name, raw in sorted(sources.items()):
                before, after = before_read(raw), after_read(raw)
                assert before.get("$type") == after.get("$type") == "CadDocument", "sealed replay refused a document"
                state = before.get("metadata", {}).get("solidworks.part_text_properties", {})
                guarded = state.get("native_manager") == "empty_key_zero_file_and_cut_list"
                if guarded:
                    assert not any(row.get("code") == "solidworks.part_text_properties_unavailable"
                        for row in after.get("diagnostics", {}).get("$tuple", ())), "property guard remains"
                    assert normalized(before) == normalized(after), "property repair changed unrelated source semantics"
                    totals[category]["guard_resolved"] += 1
                else:
                    assert before == after, "property repair changed an unaffected source"
                    totals[category]["unchanged_other_documents"] += 1
                original = reader_evidence(before, native_evidence=bounds[name])
                revised = reader_evidence(after, native_evidence=bounds[name])
                assert not (witnesses(original) - witnesses(revised)), "property repair lost a native match"
                totals[category]["native_matches"] += sum(witnesses(revised).values())
                totals[category]["archives"] += 1
                source_pins.append({"source_sha256": bounds[name]["source_sha256"],
                    "bundle_sha256": pins[role]["sha256"], "category": category})
            (args.output / "Progress.json").write_text(json.dumps(totals, sort_keys=True) + "\n")
    validate_catalogue(descriptor)
    assert totals["withheld"]["cases"] == len(withheld - unavailable) and totals["withheld"]["guard_resolved"] > 0
    result = {"schema": "kit.research.empty-manager-replay.v1", "passed": True,
        "coverage_complete": not unavailable, "requested_withheld_cases": len(withheld),
        "unavailable_withheld_cases": len(unavailable),
        "coverage_limitation": "reserved cases without independent native qualification are not replayed" if unavailable else None,
        "base_revision": base, "candidate_sources": source_hashes, "image": args.image,
        "native_volume_proof": volume_proof,
        "totals": totals, "source_pins": source_pins, "native_launches": 0,
        "native_acceptance": "not_established", "scope": "property admission and retained native matches only"}
    (args.output / "Report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "source_pins"}, sort_keys=True))


if __name__ == "__main__":
    main()
