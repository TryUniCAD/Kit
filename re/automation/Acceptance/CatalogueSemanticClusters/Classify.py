import ast
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from argparse import ArgumentParser

parser = ArgumentParser(description="Classify existing sealed catalogue receipts without decoding or native applications")
parser.add_argument("--run", type=Path, required=True)
parser.add_argument("--source", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--result-sha256", required=True)
args = parser.parse_args()
run, source, output = args.run.resolve(strict=True), args.source.resolve(strict=True), args.output.resolve()
if output.is_relative_to(run) or output.is_relative_to(source):
    parser.error("classification output must be outside the original run and source")
output.mkdir(exist_ok=False)

def read(path):
    return json.loads(path.read_bytes())

def pin(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def literal(path, name):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == name for target in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(f"missing literal {name}")

report = read(run / "CatalogueResult.json")
plan = read(run / "AuthoringPlan.json")
assert pin(run / "CatalogueResult.json") == args.result_sha256
assert set(report["samples"]) == set(plan["samples"]) and len(plan["samples"]) == 62
assert report["native_verified_samples"] == 62 and report["portable_complete"] is False
assert report["supervisor_failures"] == []
reason_counts = Counter()
reason_archives = defaultdict(set)
reason_samples = defaultdict(set)
source_nodes = Counter()
comparisons = Counter()
comparison_names = Counter()
recipes = Counter()
rows = []
for identity, sample in sorted(report["samples"].items()):
    assert sample["native_verified"] is True and sample["status"] == "decode_unresolved"
    job, = [job for job in sample["jobs"] if job["kind"] == "catalogue.decode"]
    assert len(job["result"]) == 64 and all(char in "0123456789abcdef" for char in job["result"])
    path = run / "Store/objects" / job["result"][:2] / job["result"]
    assert pin(path) == job["result"]
    wrapped = read(path)
    assert wrapped["receipt"]["job_id"] == job["id"] and wrapped["receipt"]["exit_status"] == 0
    assert wrapped["result"]["outcome"] == "completed"
    result = wrapped["result"]["records"]
    selection = plan["samples"][identity]
    recipes[selection["case"]["recipe"]] += 1
    archive_rows = []
    for archive in result["samples"]:
        key = identity + "/" + archive["file"]
        assert archive["portable_complete"] is False
        assert archive["deterministic"] is True
        counts = Counter(issue["reason"] for issue in archive.get("unresolved", []))
        for issue in archive.get("unresolved", []):
            reason = issue["reason"]
            reason_counts[reason] += 1
            reason_archives[reason].add(key)
            reason_samples[reason].add(identity)
        native = archive.get("native_source_evidence") or {}
        assert native.get("independent") is True
        for comparison in native.get("comparisons", []):
            comparisons[(comparison["scope"], comparison["status"])] += 1
            if comparison["status"] != "matched":
                comparison_names[(comparison.get("name", ""), comparison["status"])] += 1
        names = {comparison["path"].removesuffix("/name"): comparison["name"] for comparison in native.get("comparisons", []) if "name" in comparison}
        for issue in archive.get("unresolved", []):
            if issue["reason"] == "native_only_record":
                source_nodes[names.get(issue["path"].removesuffix("/definition"), issue["path"])] += 1
        archive_rows.append({"file": archive["file"], "source_sha256": archive["source_sha256"], "neutral_sha256": archive.get("neutral_sha256"), "status": archive["status"], "reasons": dict(counts), "native_comparison_nonmatches": [comparison for comparison in native.get("comparisons", []) if comparison["status"] != "matched"]})
    rows.append({"sample": identity, "feature": selection["feature"], "recipe": selection["case"]["recipe"], "result_sha256": job["result"], "receipt_sha256": job["receipt"], "archives": archive_rows})

catalogue = read(source / "re/solidworks/PlannerCatalog/Sources/FeaturePlan.json")
specs = read(source / "re/automation/FeatureRecipeSpecs.json")
scope_families = set(specs["scope"]["solidworks"]["families"])
written = {key: recipe for recipe in specs["recipes"] for key in recipe.get("entries", {}).get("solidworks", [])}
builders = literal(source / "re/automation/CaptureTools/Catalogue/Recipes/RecipeRegistry.py", "KRecipeBuilders")
paired_modes = literal(source / "re/automation/InferenceGrid/Authoring/ReadCases.py", "KRecipeModes")
missing = []
for family in catalogue["families"]:
    for feature in family["subfeatures"]:
        key = feature["id"]
        status = plan["features"]["solidworks"][key]["status"]
        if status != "authoring_recipe_unavailable":
            continue
        recipe = written.get(key)
        modes = []
        if recipe is None:
            bucket = "missing_written_recipe_in_scope" if family["id"] in scope_families else "outside_written_recipe_scope"
        elif recipe.get("pair_recipe"):
            modes = sorted(mode for mode, keys in paired_modes.items() if recipe["pair_recipe"] in keys)
            bucket = "reserved_for_other_capture_mode" if plan["mode"] not in modes and modes else "registered_route_not_selected"
        elif recipe["id"] not in builders:
            bucket = "written_recipe_without_native_builder"
        else:
            builder = builders[recipe["id"]]
            modes = sorted(builder["modes"]) if "solidworks" in builder["applications"] else []
            bucket = "reserved_for_other_capture_mode" if modes and plan["mode"] not in modes else "registered_route_not_selected"
        missing.append({"feature": key, "name": feature["name"], "family": family["id"], "domain": family["domain"], "wave": family["wave"], "bucket": bucket, "written_recipe": None if recipe is None else recipe["id"], "allowed_modes": modes, "family_dependencies": family["dependencies"], "feature_dependencies": feature["dependencies"], "api_anchors": feature["api_anchors"], "option_domain_status": feature["option_domain_status"]})
assert len(missing) == 575
summary = {"source_revision": plan["source_revision"], "result_sha256": pin(run / "CatalogueResult.json"), "plan_sha256": pin(run / "AuthoringPlan.json"), "native_verified_samples": 62, "archives": sum(len(row["archives"]) for row in rows), "recipes": dict(sorted(recipes.items())), "unresolved": [{"reason": reason, "occurrences": count, "archives": len(reason_archives[reason]), "samples": len(reason_samples[reason])} for reason, count in sorted(reason_counts.items())], "native_comparisons": [{"scope": scope, "status": status, "count": count} for (scope, status), count in sorted(comparisons.items())], "nonmatched_native_names": [{"name": name, "status": status, "count": count} for (name, status), count in sorted(comparison_names.items())], "native_only_feature_labels": dict(sorted(source_nodes.items())), "missing_recipe_buckets": dict(sorted(Counter(row["bucket"] for row in missing).items())), "missing_recipe_families": dict(sorted(Counter(row["family"] for row in missing).items())), "portable_complete": False, "qualification": "receipt classification only not new decoding or native acceptance"}
for name, value in (("Summary.json", summary), ("Samples.json", rows), ("MissingRecipes.json", missing)):
    (output / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({key: value for key, value in summary.items() if key not in {"native_only_feature_labels", "missing_recipe_families"}}, indent=2))
