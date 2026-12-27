# SPDX-License-Identifier: MIT

# Keep fixture mutations isolated across process runs.
from copy import deepcopy
# Produce stable pins for producer-shaped synthetic snapshots.
from hashlib import sha256
# Encode snapshots and inspect process reports.
import json
# Keep every generated artifact below the private output directory.
from pathlib import Path
# Verify both public command boundaries.
import subprocess
# Use the interpreter that launched the process smoke.
import sys


# Identify two artificial original files without creating CAD files.
SOURCE, OTHER = "1" * 64, "2" * 64
# Distinguish two features that share a ranked owner signature.
FEATURE, SAME_TYPE = "sldprt:feature:10", "sldprt:feature:30"
# Identify the synthetic producer slot and contract.
SLOT = "fixture-part"
# Tie the fixture envelope to the inspected producer revision.
REVISION = "777d8b10b823879bee409d79693369d2cd846a26"
# Reuse the materialized scripts for every subprocess.
ROOT = Path(__file__).resolve().parent


# Serialize canonical producer metadata independently of the diagnostic.
def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


# Derive producer identifiers from synthetic data.
def digest(data):
    return sha256(canonical(data)).hexdigest()


# Write each named snapshot and capture its byte pin.
def write(path, data):
    raw = data if isinstance(data, bytes) else canonical(data)
    path.write_bytes(raw)
    return sha256(raw).hexdigest()


# Reproduce the actual exact-field grouping tuple, including non-ASCII metadata.
def gap_key(row):
    return {key: row[key] for key in ("stage", "reason", "owner", "category", "field") if key in row}


# Update a valid grouping without accidentally repairing intentionally stale test cases.
def regroup(case):
    gap, binding = case["ranking"]["ranked"][0], case["binding"]
    gap["gap"] = digest(gap_key(gap))[:16]
    for part in case["ranking"]["parts"].values():
        part["gaps"] = [gap["gap"]]
    binding.update(gap=gap["gap"], ranked_field=gap.get("field"), ranked_owner=deepcopy(gap["owner"]))


# Recreate the pinned native observation shape with deliberately different numeric values.
def features(owner, other, field, kind):
    result = []
    for name in (owner, other):
        operation = {field: True if kind == "boolean" else 7}
        entry = dict(name=name, type="SyntheticFeature", suppressed=False, error_code=0, warning=False,
                     operation=operation, dimensions=[dict(name="D1", system_value=7)])
        result.append(entry)
    return result


# Construct producer-shaped reports and a separately asserted synthetic mapping.
def fixtures(worker="learning", field="end_condition", explicit=True):
    kind = "boolean" if worker == "switches" else "number"
    owner, alternate = ("FixtureOwner", "OtherOwner") if worker in ("switches", "resolved") else (
        "RecipeFeature", "OtherOwner")
    key = f"{field}@{owner}" if worker == "switches" else f"D1@{owner}" if worker == "resolved" else (
        "fixture_projection" if explicit else field)
    unit = "m" if field.endswith("_m") else "rad" if field.endswith("_rad") else "1"
    projected = False if kind == "boolean" else dict(value=3, unit=unit)
    if explicit and kind == "number":
        projected["field"] = field
    owner_signature = dict(kind="Extrusion", native_type="SyntheticFeature", definition="ExtrusionFeature",
                           native_class="FixtureÀ", family_code=0, operation_code=1, termination_code=2,
                           start_condition="offset")
    parts = {
        source: dict(paths=[f"never-opened/{source}.SLDPRT"], split="unregistered", design="d" * 64,
                     strict=True, gaps=[], coverage={}, representations={}, class_identities={},
                     roster=[[feature, owner_signature["native_type"]]])
        for source, feature in ((SOURCE, FEATURE), (OTHER, "sldprt:feature:20"))
    }
    sources = {
        source: dict(features=[part["roster"][0][0]], evidence=["/feature_timeline/$tuple/6/definition/end_condition/value"])
        for source, part in parts.items()
    }
    gap = dict(stage="uninterpreted_code", reason="value native:8136:#", category="format", owner=owner_signature,
               field="end_condition", designs=1, blocked=0, files=2, occurrences=2, confidence="exact_class",
               sources=sources, usable_sources=[SOURCE, OTHER])
    ranking = dict(schema_version=1, scope="research_only", capture_authorized=False,
                   native_acceptance="not_established", reader_revision="4" * 40, rule_sha256="5" * 64,
                   designs=1, parts=parts, unavailable={}, ranked=[gap])
    roster = dict(batch="6" * 24, key="6" * 24, held={},
                  files={"test/first.SLDPRT": SOURCE, "test/other.SLDPRT": OTHER})
    field_map = {key: projected}
    if worker in ("switches", "resolved"):
        alternate_key = key.rsplit("@", 1)[0] + "@" + alternate
        field_map[alternate_key] = deepcopy(projected)
    native = dict(open_status=dict(errors=0, warnings=0), body_count=1,
                  feature_tree=features(owner, alternate, field, kind))
    rule = dict(worker=worker, revision="7" * 40, rule="8" * 64)
    frozen = dict(control_exposure_version=2, registry=dict(rules={SLOT: rule}), fields={SLOT: sorted(field_map)},
                  held={}, native_acceptance="not_established")
    batch = dict(revision="7" * 40, baseline=digest(frozen), coverage_sha256="9" * 64, build="synthetic",
                 portable_complete=False, native_acceptance="not_established", unqualified=[], held=[],
                 matched=[dict(source=source, slot=SLOT, checkpoint="a" * 64, native=digest(native),
                               fields=deepcopy(field_map)) for source in (SOURCE, OTHER)])
    binding = dict(schema_version=1, evidence_id="synthetic-map", source_sha256=SOURCE, feature_id=FEATURE,
                   baseline=batch["baseline"], slot=SLOT, checkpoint="a" * 64, native=digest(native),
                   projected_key=key, unit=unit, value_kind=kind)
    if explicit and kind == "number":
        binding["projected_field"] = field
    case = dict(ranking=ranking, roster=roster, field_batch=batch, binding=binding)
    regroup(case)
    ranked = dict(source_sha256=SOURCE, gap=gap["gap"], stage=gap["stage"], field=gap["field"],
                  owner=deepcopy(gap["owner"]), feature_id=FEATURE)
    projected = dict(source_sha256=SOURCE, baseline=batch["baseline"], slot=SLOT, checkpoint="a" * 64,
                     native=digest(native), key=key, worker=worker, owner=owner, operation=field,
                     dimension="D1" if worker == "resolved" else None, unit=unit, value_kind=kind)
    case["evidence"] = dict(schema_version=1, evidence_id="synthetic-map", contract_revision=REVISION,
                            basis="synthetic endpoint record", ranked=ranked, projected=projected,
                            frozen_record=frozen, native_observation=native)
    return case


# Invoke a public script in a fresh process with local paths and no bytecode writes.
def run(script, folder, arguments):
    return subprocess.run([sys.executable, "-E", "-s", "-B", str(ROOT / script), *arguments], cwd=folder,
                          capture_output=True, timeout=15, check=False)


# Preserve the fixture and assert status, absence of comparison values and exact refusal reason.
def scenario(root, name, case, missing=None, omit=(), bad_pin=(), overwrite=None):
    folder = root / name
    folder.mkdir()
    gap = case["ranking"]["ranked"][0]["gap"]
    arguments = ["--source-sha256", SOURCE, "--gap", gap]
    pins = {}
    for label in ("ranking", "roster", "field_batch"):
        pins[label] = write(folder / (label + ".json"), case[label])
    case["binding"].setdefault("input_sha256", pins)
    case["evidence"]["ranked"]["ranking_sha256"] = pins["ranking"]
    case["evidence"]["projected"]["field_batch_sha256"] = pins["field_batch"]
    for label in ("ranking", "roster", "field_batch", "binding", "evidence"):
        if label in omit:
            continue
        name_on_disk = label + ".json"
        option = "--" + label.replace("_", "-")
        pin = pins[label] if label in pins else write(
            folder / name_on_disk, overwrite[1] if overwrite and overwrite[0] == label else case[label])
        arguments.extend([option, name_on_disk])
        if label + "_pin" not in omit:
            arguments.extend([option + "-sha256", "0" * 64 if label in bad_pin else pin])
    return verify(folder, name, run("CompareRankedField.py", folder, arguments), missing)


# Inspect the actual CLI JSON for both adapted and original inputs.
def verify(folder, name, process, missing):
    assert not process.stderr, (name, process.stderr)
    (folder / "comparison.json").write_bytes(process.stdout)
    report = json.loads(process.stdout)
    assert report["repair_credit"] is False, (name, report)
    assert report["current_qualification"] == report["retry_eligibility"] == "not_checked", (name, report)
    assert report["unseen_validation"] == report["native_acceptance"] == "not_established", (name, report)
    assert report["correspondence"]["status"] == "unproven", (name, report)
    assert report["value_comparison"] == dict(status="missing_input", input="independent_ranked_value"), (name, report)
    if missing is None:
        assert process.returncode == 0 and report["status"] == "binding_metadata_consistent", (name, report)
        assert "value" not in report["projection"], (name, report)
    else:
        assert process.returncode == 3 and report["status"] == "missing_input", (name, report)
        assert report["missing_input"]["input"] == missing, (name, report)
        assert "projection" not in report, (name, report)
    return dict(case=name, exit=process.returncode, result=missing or report["status"])


# Add a distinct same-type feature without assigning evidence by roster order.
def add_same_type(case):
    ranking = case["ranking"]
    ranking["parts"][SOURCE]["roster"].append([SAME_TYPE, "SyntheticFeature"])
    ranking["ranked"][0]["sources"][SOURCE]["features"].append(SAME_TYPE)


# Sync a changed observation for cases that deliberately test ambiguity under a valid digest.
def pin_observation(case):
    pin = digest(case["evidence"]["native_observation"])
    case["field_batch"]["matched"][0]["native"] = pin
    case["binding"]["native"] = case["evidence"]["projected"]["native"] = pin



def process_suite(root):
    results = []
    for name, case, missing in (
        ("numeric", fixtures(), None),
        ("numeric_fallback", fixtures(explicit=False), None),
        ("boolean", fixtures("switches"), None),
        ("resolved", fixtures("resolved"), None),
        ("depth_m_explicit", fixtures(field="depth_m"), "independent_ranked_mapping"),
        ("depth_m_fallback", fixtures(field="depth_m", explicit=False), "independent_ranked_mapping"),
        ("angle_rad", fixtures(field="angle_rad"), "independent_ranked_mapping"),
    ):
        results.append(scenario(root, name, case, missing))
    for label in ("binding", "evidence"):
        expected = "independent_binding_evidence" if label == "evidence" else label
        results.append(scenario(root, "missing_" + label, fixtures(), expected, omit=(label,)))
        results.append(scenario(root, "missing_" + label + "_pin", fixtures(), expected + "_sha256",
                                omit=(label + "_pin",)))
        results.append(scenario(root, "wrong_" + label + "_pin", fixtures(), expected, bad_pin=(label,)))
        duplicate = b'{"schema_version":1,"schema_version":1}'
        results.append(scenario(root, "duplicate_" + label + "_key", fixtures(), expected,
                                overwrite=(label, duplicate)))
    for key, value in {
        "input_sha256": {}, "source_sha256": OTHER, "gap": "0" * 16, "ranked_field": "other_field",
        "feature_id": "sldprt:feature:20", "baseline": "0" * 64, "slot": "other-slot",
        "checkpoint": "0" * 64, "native": OTHER, "projected_key": "unknown", "projected_field": "other_field",
        "value_kind": "scalar", "unit": "mm", "evidence_id": "",
    }.items():
        case = fixtures()
        case["binding"][key] = value
        results.append(scenario(root, "mismatched_" + key, case, "binding." + key))
    results.extend(refusals(root))
    return results


# Exercise source guards, endpoint swaps, stale grouping and incompatible producer shapes.
def refusals(root):
    results = []
    case = fixtures()
    add_same_type(case)
    results.append(scenario(root, "same_type_original_feature", deepcopy(case)))
    case["binding"]["feature_id"] = SAME_TYPE
    results.append(scenario(root, "same_type_feature_swap", case, "independent_ranked_endpoint"))

    case = fixtures("switches")
    results.append(scenario(root, "same_type_original_owner", deepcopy(case)))
    case["binding"]["projected_key"] = "end_condition@OtherOwner"
    results.append(scenario(root, "same_type_owner_swap", case, "independent_projected_endpoint"))

    case = fixtures("resolved")
    case["evidence"]["native_observation"]["feature_tree"][0]["dimensions"] *= 2
    pin_observation(case)
    results.append(scenario(root, "duplicate_dimension", case, "native_dimension"))

    case = fixtures("switches")
    tree = case["evidence"]["native_observation"]["feature_tree"]
    tree.append(deepcopy(tree[0]))
    pin_observation(case)
    results.append(scenario(root, "duplicate_native_owner", case, "native_feature_owner"))

    case = fixtures()
    case["ranking"]["parts"][SOURCE]["roster"] *= 2
    results.append(scenario(root, "duplicate_roster_id", case, "ranked_feature_owner"))

    case = fixtures()
    gap = case["ranking"]["ranked"][0]
    gap["sources"][SOURCE]["features"] *= 2
    results.append(scenario(root, "duplicate_gap_feature", case, "ranked_features"))

    for name, change in (
        ("stale_owner", {"owner": dict(fixtures()["binding"]["ranked_owner"], operation_code=99)}),
        ("stale_reason", {"reason": "value native:999:#"}),
        ("stale_category", {"category": "infrastructure"}),
        ("stale_stage", {"stage": "directions"}),
        ("stale_field", {"field": "direction"}),
    ):
        case = fixtures()
        case["ranking"]["ranked"][0].update(change)
        results.append(scenario(root, name, case, "ranked_grouping"))

    case = fixtures()
    case["ranking"]["ranked"][0].pop("field")
    regroup(case)
    results.append(scenario(root, "unnamed_ranked_field", case, "ranked_field"))

    case = fixtures()
    case["ranking"]["ranked"][0]["stage"] = "invented"
    regroup(case)
    results.append(scenario(root, "unsupported_ranked_stage", case, "ranked_field"))

    case = fixtures()
    case["binding"]["ranked_owner"]["family_code"] = False
    results.append(scenario(root, "owner_code_type_mismatch", case, "binding.ranked_owner"))

    case = fixtures()
    case["roster"]["files"]["test/alias.SLDPRT"] = SOURCE
    results.append(scenario(root, "original_alias", case, "coherent_intake_and_ranking"))

    case = fixtures()
    case["field_batch"]["matched"].pop(0)
    results.append(scenario(root, "absent_projection", case, "source_projection"))

    case = fixtures()
    case["field_batch"]["unqualified"].append(SLOT)
    results.append(scenario(root, "unqualified", case, "qualified_field_batch_snapshot"))

    case = fixtures()
    case["field_batch"]["matched"].pop(0)
    case["field_batch"]["held"].append(dict(source=SOURCE, slot=SLOT, reason="synthetic hold"))
    results.append(scenario(root, "held", case, "qualified_source_projection"))

    case = fixtures()
    case["ranking"]["parts"][SOURCE]["split"] = "holdout"
    case["ranking"]["ranked"][0]["usable_sources"].remove(SOURCE)
    results.append(scenario(root, "synthetic_reserved_split", case, "eligible_source_split"))

    case = fixtures(field="depth_m")
    case["binding"]["unit"] = "rad"
    case["field_batch"]["matched"][0]["fields"]["fixture_projection"]["unit"] = "rad"
    results.append(scenario(root, "agreed_wrong_unit", case, "projected_unit"))

    case = fixtures()
    case["binding"]["unit"] = "rad"
    results.append(scenario(root, "conflicting_units", case, "projected_unit"))

    case = fixtures()
    case["field_batch"]["matched"][0]["fields"]["fixture_projection"]["value"] = True
    results.append(scenario(root, "boolean_as_number", case, "projected_value_kind"))

    case = fixtures("switches")
    case["field_batch"]["matched"][0]["fields"]["end_condition@FixtureOwner"] = 0
    results.append(scenario(root, "number_as_boolean", case, "projected_value_kind"))

    case = fixtures("switches")
    case["binding"]["projected_key"] = "end_condition@@FixtureOwner"
    case["field_batch"]["matched"][0]["fields"]["end_condition@@FixtureOwner"] = False
    results.append(scenario(root, "malformed_switch_key", case, "switch_key"))

    case = fixtures("learning")
    case["binding"].update(value_kind="boolean", projected_key="field@FixtureOwner")
    case["binding"].pop("projected_field")
    case["field_batch"]["matched"][0]["fields"] = {"field@FixtureOwner": False}
    case["evidence"]["frozen_record"]["fields"][SLOT] = ["field@FixtureOwner"]
    baseline = digest(case["evidence"]["frozen_record"])
    case["binding"]["baseline"] = case["field_batch"]["baseline"] = baseline
    results.append(scenario(root, "numeric_worker_boolean", case, "projected_worker_kind"))

    case = fixtures()
    case["evidence"]["frozen_record"]["registry"]["rules"][SLOT]["worker"] = "resolved"
    results.append(scenario(root, "altered_frozen_worker", case, "frozen_registry"))

    case = fixtures()
    case["evidence"]["native_observation"]["body_count"] = 2
    results.append(scenario(root, "altered_native_digest", case, "native_observation"))

    case = fixtures()
    case["field_batch"]["matched"][0]["fields"]["extra"] = dict(value=0, unit="1")
    results.append(scenario(root, "stale_frozen_roster", case, "frozen_field_roster"))
    return results


if __name__ == "__main__":
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(prefix="RankedField-") as folder:
        cases = process_suite(Path(folder))
        print(f"{len(cases)} synthetic process cases passed")
