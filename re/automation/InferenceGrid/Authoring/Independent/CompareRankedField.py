# SPDX-License-Identifier: MIT

# Expose a single offline comparison through an explicit command-line contract.
import argparse
# Recompute the producer's canonical metadata identifiers.
from hashlib import sha256
# Apply the producer's finite scalar check.
from math import isfinite
# Validate the producer's exact field path and grouped stage.
import re
# Preserve exact JSON types when checking the bound owner signature.
import json
# Limit the diagnostic to explicitly named metadata paths.
from pathlib import Path

# Use the exact source identity and snapshot checks from the inspected checkout.
from JoinFieldBatch import batch_rows, finite_number, hex_id, original_rows, read_pinned, text, unique_keys


# Record the repository revision that defines the three producer contracts.
REFERENCE_REVISION = "777d8b10b823879bee409d79693369d2cd846a26"
# Fix the owner shape to GapRanking.signature at the inspected revision.
OWNER_KEYS = frozenset({
    "kind", "native_type", "definition", "native_class", "family_code",
    "operation_code", "termination_code", "start_condition",
})


# Match the grouping categories and registry workers at the pinned revision.
CATEGORIES = ("format", "housekeeping", "tool_fault", "infrastructure")
# Use the registry's worker vocabulary, including the dedicated tangent slot.
WORKERS = ("learning", "diameter", "precision", "resolved", "switches", "collision", "tangent")

# Preserve a machine-readable explanation when a comparison cannot be established.
class MissingInput(ValueError):
    # Keep the requested evidence separate from its explanation.
    def __init__(self, evidence, reason):
        super().__init__(reason)
        self.evidence = evidence


# Stop at the first unestablished precondition without exposing projection values.
def need(condition, evidence, reason):
    if not condition:
        raise MissingInput(evidence, reason)


# Authenticate the exact bytes supplied for each snapshot before parsing them.
def read_snapshot(label, path, pin):
    need(path is not None, label, f"supply the {label} JSON snapshot")
    need(pin is not None, label + "_sha256", f"supply the independently recorded {label} SHA-256")
    try:
        raw = read_pinned(label, path, pin)
        return json.loads(raw, object_pairs_hook=unique_keys, parse_float=finite_number,
                          parse_constant=finite_number)
    except (OSError, ValueError, RecursionError) as error:
        raise MissingInput(label, str(error)) from error



# Reproduce Records.digest for grouping, the frozen baseline and the native observation.
def metadata_digest(record, label):
    try:
        raw = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                         allow_nan=False).encode("utf-8")
    except (ValueError, RecursionError) as error:
        raise MissingInput(label, "invalid canonical metadata") from error
    need(len(raw) <= 1024 * 1024, label, "canonical metadata exceeds the producer’s 1 MiB limit")
    return sha256(raw).hexdigest()


# Recompute the ID from the exact grouping tuple published by GapRanking.Rank.
def check_gap_id(gap):
    need(text(gap.get("stage")) and text(gap.get("reason")) and gap.get("category") in CATEGORIES
         and "owner" in gap, "ranked_grouping", "gap lacks producer grouping members")
    key = {name: gap[name] for name in ("stage", "reason", "owner", "category")}
    if "field" in gap:
        key["field"] = gap["field"]
    need(metadata_digest(key, "ranked_grouping")[:16] == gap["gap"],
         "ranked_grouping", "gap ID differs from the producer’s grouping digest")


# Select exactly one source and gap, using whole pinned reports and the intake identity rules.
def select(ranking, roster, batch, source, gap_id):
    try:
        originals, parts, unavailable = original_rows(roster, ranking)
    except ValueError as error:
        raise MissingInput("coherent_intake_and_ranking", str(error)) from error
    try:
        replay = batch_rows(batch)
    except ValueError as error:
        raise MissingInput("qualified_field_batch_snapshot", str(error)) from error
    need(source in originals, "original_source", "source SHA-256 is absent from the pinned intake")
    need(source not in unavailable, "ranked_source", "source ranking is unavailable")
    part = parts[source]
    need(part["split"] in ("discovery", "unregistered"), "eligible_source_split",
         "source is reserved by the pinned ranking")
    need(gap_id in part["gaps"], "source_gap", "the requested gap is absent from this source's ranking")
    gap = next(row for row in ranking["ranked"] if row["gap"] == gap_id)
    check_gap_id(gap)
    need(text(gap.get("field")), "ranked_field", "the requested gap names no exact field")
    owner = gap.get("owner")
    need(isinstance(owner, dict) and owner.keys() == OWNER_KEYS and text(owner.get("kind"))
         and all(owner[key] is None or text(owner[key]) for key in ("native_type", "native_class", "definition"))
         and all(owner[key] is None or type(owner[key]) is int for key in (
             "family_code", "operation_code", "termination_code"))
         and (owner["start_condition"] is None or text(owner["start_condition"]))
         and text(owner["native_type"]),
         "ranked_owner", "the requested gap lacks a typed owner signature")
    ranked_features = gap["sources"][source]
    features = ranked_features.get("features") if isinstance(ranked_features, dict) else None
    need(isinstance(features, list) and bool(features) and all(text(feature) for feature in features)
         and len(features) == len(set(features)), "ranked_features",
         "the requested gap lacks an unambiguous inventory of source feature identifiers")
    row = replay.get(source)
    need(row is not None, "source_projection", "FieldBatch contains no row for this source SHA-256")
    need(row["status"] == "matched", "qualified_source_projection",
         "FieldBatch held the requested source")
    projection = next(row for row in batch["matched"] if row["source"] == source)
    return part, gap, features, projection


# Validate the caller’s declaration before checking the separate endpoint record.
def bound_field(binding, pins, source, part, gap, features, batch, projection):
    need(isinstance(binding, dict) and type(binding.get("schema_version")) is int
         and binding["schema_version"] == 1, "binding_schema_version", "expected one schema version 1 binding")
    expected = {
        "input_sha256": pins,
        "source_sha256": source,
        "gap": gap["gap"],
        "ranked_field": gap["field"],
        "ranked_owner": gap["owner"],
        "baseline": batch["baseline"],
        "slot": projection["slot"],
        "checkpoint": projection["checkpoint"],
        "native": projection["native"],
    }
    allowed = expected.keys() | {
        "schema_version", "evidence_id", "feature_id", "projected_key", "projected_field", "unit", "value_kind",
    }
    need(binding.keys() <= allowed, "binding_schema", "unexpected members in the single binding")
    for key, value in expected.items():
        need(key in binding and json.dumps(binding[key], sort_keys=True) == json.dumps(value, sort_keys=True),
             "binding." + key, f"binding must pin the exact {key} of the selected evidence")
    need(text(binding.get("evidence_id")), "binding.evidence_id",
         "the binding must name its separate endpoint record")
    feature = binding.get("feature_id")
    need(text(feature) and feature in features, "binding.feature_id",
         "binding must identify one exact feature of this source and gap")
    roster = part.get("roster")
    need(isinstance(roster, list) and all(isinstance(item, list) and len(item) == 2 for item in roster),
         "ranked_feature_roster", "the ranked part does not identify its feature roster")
    occurrences = [entry for entry in roster if entry[0] == feature]
    need(occurrences == [[feature, gap["owner"]["native_type"]]], "ranked_feature_owner",
         "the selected feature must appear once in the ranked part with the bound owner type")
    key = binding.get("projected_key")
    need(text(key) and key in projection["fields"], "binding.projected_key",
         "binding must name an exact key in the matched FieldBatch projection")
    return key



# Check the declared kind and producer unit even when endpoint evidence is unavailable.
def projection_type(binding, key, projected):
    kind, unit = binding.get("value_kind"), binding.get("unit")
    need(kind in ("number", "boolean"), "binding.value_kind", "declare number or boolean explicitly")
    need(unit in ("m", "rad", "1"), "binding.unit", "declare the exact unit m, rad, or 1 explicitly")
    if kind == "boolean":
        need(type(projected) is bool, "projected_value_kind", "bound boolean requires a JSON boolean")
        need(unit == "1", "projected_unit", "bound boolean requires the dimensionless unit 1")
        need("projected_field" not in binding, "binding.projected_field",
             "boolean projections provide an exact key without a separate field member")
        return split_key(key, "switch_key")[0]
    need(isinstance(projected, dict) and finite_scalar(projected.get("value")),
         "projected_value_kind", "bound number requires the producer’s finite numeric value object")
    if "field" in projected or "projected_field" in binding:
        need(text(projected.get("field")) and binding.get("projected_field") == projected["field"],
             "binding.projected_field", "bind the exact field member present in the projection")
    field = projected.get("field", key)
    expected = "m" if field.endswith("_m") else "rad" if field.endswith("_rad") else "1"
    need(projected.get("unit") == unit == expected, "projected_unit",
         "binding and projection must use the producer unit for the effective operation field")
    return field


# Refuse boolean coercion and integers outside the producer’s finite scalar domain.
def finite_scalar(value):
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


# Require one complete field or dimension name and one owner for keyed workers.
def split_key(key, label):
    parts = key.split("@")
    need(len(parts) == 2 and all(text(part) for part in parts), label, "expected exactly name@owner")
    return parts


# Check the stages that GapRanking.exact_field can publish.
def check_ranked_stage(gap, source, unit):
    stage, field = gap["stage"], gap["field"]
    need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", field), "ranked_field", "invalid producer field identifier")
    if stage == "missing_extrusion_direction":
        need(field == "direction" and gap["owner"]["definition"] == "ExtrusionFeature",
             "ranked_field", "missing direction requires an extrusion direction field")
        raise MissingInput("independent_ranked_mapping", "no supported mapping links a scalar or boolean projection to the missing extrusion direction")
    need(stage == "uninterpreted_code" and gap["reason"].startswith("value native:"),
         "ranked_field", "the producer emits exact fields only for unresolved native enums and missing directions")
    paths = gap["sources"][source].get("evidence")
    pattern = r"/feature_timeline/\$tuple/[0-9]+/definition/" + re.escape(field) + r"/value"
    need(isinstance(paths, list) and 1 <= len(paths) <= 4
         and all(isinstance(path, str) and re.fullmatch(pattern, path) for path in paths),
         "ranked_field", "the enum group lacks producer field evidence paths")
    need(unit == "1", "independent_ranked_mapping", "a dimensional scalar cannot stand for an unresolved enum")


# Resolve worker and roster from the record that FieldBatch binds to its baseline.
def select_worker(record, batch, projection):
    baseline, slot = batch["baseline"], projection["slot"]
    need(isinstance(record, dict) and metadata_digest(record, "frozen_registry") == baseline,
         "frozen_registry", "frozen record does not reproduce the FieldBatch baseline")
    need(type(record.get("control_exposure_version")) is int and record["control_exposure_version"] == 2
         and record.get("native_acceptance") == "not_established" and isinstance(record.get("held"), dict),
         "frozen_registry", "invalid frozen record scope or exposure version")
    registry, fields = record.get("registry"), record.get("fields")
    rules = registry.get("rules") if isinstance(registry, dict) else None
    item = rules.get(slot) if isinstance(rules, dict) else None
    need(isinstance(item, dict) and item.get("worker") in WORKERS
         and item["worker"] not in record["held"] and hex_id(item.get("rule")) and hex_id(item.get("revision"), 40),
         "frozen_slot", "baseline lacks a producer worker and rule for the selected slot")
    need(isinstance(fields, dict) and fields.get(slot) == sorted(projection["fields"]),
         "frozen_field_roster", "projected keys differ from the frozen slot roster")
    return item["worker"]


# Resolve the exact owner and optional dimension with the pinned worker’s semantics.
def operation_endpoint(worker, key, kind):
    need((kind == "boolean") == (worker == "switches"), "projected_worker_kind",
         "only the switches worker accepts bare boolean projections at this revision")
    if worker == "switches":
        return split_key(key, "switch_key")[1], None
    if worker == "resolved":
        dimension, owner = split_key(key, "resolved_key")
        return owner, dimension
    return "RecipeFeature", None


# Check the uniquely named active owner in the observation already pinned by FieldBatch.
def check_native(observation, pin, owner, dimension, field, kind):
    need(isinstance(observation, dict) and metadata_digest(observation, "native_observation") == pin,
         "native_observation", "separate observation does not reproduce the FieldBatch native digest")
    tree = observation.get("feature_tree")
    need(observation.get("open_status") == {"errors": 0, "warnings": 0}
         and type(observation.get("body_count")) is int and observation["body_count"] > 0
         and isinstance(tree, list) and all(isinstance(feature, dict) for feature in tree),
         "native_feature_owner", "observation lacks a native feature tree")
    matches = [feature for feature in tree if feature.get("name") == owner]
    need(len(matches) == 1, "native_feature_owner", "observation must name exactly one projected owner")
    feature = matches[0]
    need(feature.get("suppressed") is False and type(feature.get("error_code")) is int
         and feature["error_code"] == 0, "native_feature_owner", "projected owner must be active and error-free")
    operation = feature.get("operation")
    need(isinstance(operation, dict), "native_operation", "observed owner lacks an operation")
    if field == "translation_x_m":
        components = operation.get("translation_m")
        value = components[0] if isinstance(components, list) and components else None
    else:
        value = operation.get(field)
    need(type(value) is bool if kind == "boolean" else finite_scalar(value),
         "native_operation", "observed operation does not carry the projected value kind")
    if dimension is not None:
        dimensions = feature.get("dimensions")
        need(isinstance(dimensions, list) and all(isinstance(item, dict) for item in dimensions),
             "native_dimension", "observed resolved owner lacks a dimension roster")
        matches = [item for item in dimensions if item.get("name") == dimension]
        need(len(matches) == 1 and finite_scalar(matches[0].get("system_value")),
             "native_dimension", "resolved key must identify exactly one observed numeric dimension")


# Compare the two separately pinned endpoint declarations without treating them as proof.
def check_independent(evidence, binding, ranked, projected, batch, projection):
    need(isinstance(evidence, dict) and type(evidence.get("schema_version")) is int
         and evidence["schema_version"] == 1 and evidence.get("contract_revision") == REFERENCE_REVISION
         and evidence.get("evidence_id") == binding["evidence_id"] and text(evidence.get("basis")),
         "independent_binding_evidence", "expected a version 1 endpoint record with a matching ID and cited basis")
    need(json.dumps(evidence.get("ranked"), sort_keys=True) == json.dumps(ranked, sort_keys=True),
         "independent_ranked_endpoint", "separate evidence does not select this exact ranked source, owner and feature")
    worker = select_worker(evidence.get("frozen_record"), batch, projection)
    owner, dimension = operation_endpoint(worker, projected["key"], projected["value_kind"])
    projected.update(worker=worker, owner=owner, dimension=dimension)
    need(json.dumps(evidence.get("projected"), sort_keys=True) == json.dumps(projected, sort_keys=True),
         "independent_projected_endpoint", "separate evidence does not select this exact worker, owner and operation")
    check_native(evidence.get("native_observation"), projected["native"], owner, dimension,
                 projected["operation"], projected["value_kind"])


# Report the checked metadata and retain unproven correspondence and value states.
def compare(args, report):
    pins = {label: getattr(args, label + "_sha256") for label in ("ranking", "roster", "field_batch")}
    ranking, roster, batch = (
        read_snapshot(label, getattr(args, label), pin) for label, pin in pins.items()
    )
    source = args.source_sha256
    part, gap, features, projection = select(ranking, roster, batch, source, args.gap)
    binding = read_snapshot("binding", args.binding, args.binding_sha256)
    key = bound_field(binding, pins, source, part, gap, features, batch, projection)
    field = projection_type(binding, key, projection["fields"][key])
    check_ranked_stage(gap, source, binding["unit"])
    evidence = read_snapshot("independent_binding_evidence", args.evidence, args.evidence_sha256)
    need(args.binding_sha256 != args.evidence_sha256, "independent_binding_evidence",
         "supply the separate endpoint record under its own custody pin")
    ranked = dict(source_sha256=source, ranking_sha256=pins["ranking"], gap=gap["gap"], stage=gap["stage"],
                  field=gap["field"], owner=gap["owner"], feature_id=binding["feature_id"])
    projected = dict(field_batch_sha256=pins["field_batch"], source_sha256=source,
                     baseline=batch["baseline"], slot=projection["slot"], checkpoint=projection["checkpoint"],
                     native=projection["native"], key=key, operation=field, unit=binding["unit"],
                     value_kind=binding["value_kind"])
    check_independent(evidence, binding, ranked, projected, batch, projection)
    report.update(
        status="binding_metadata_consistent",
        input_sha256=dict(pins, binding=args.binding_sha256, evidence=args.evidence_sha256),
        binding_evidence_id=binding["evidence_id"],
        ranking=ranked,
        projection=projected,
    )


# Emit one JSON report on stdout and use exit 3 for missing or incompatible evidence.
def main():
    parser = argparse.ArgumentParser(description="Check one offline ranked-field binding’s metadata.", allow_abbrev=False)
    for label in ("ranking", "roster", "field-batch", "binding", "evidence"):
        required = label not in ("binding", "evidence")
        parser.add_argument("--" + label, type=Path, required=required)
        parser.add_argument("--" + label + "-sha256", required=required)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--gap", required=True)
    args = parser.parse_args()
    if not hex_id(args.source_sha256) or not hex_id(args.gap, 16):
        parser.error("supply a 64-digit source SHA-256 and 16-digit gap ID in lowercase hex")
    report = dict(schema_version=1, scope="offline_ranked_field_binding_metadata_only", source_sha256=args.source_sha256,
                  gap=args.gap, contract_revision=REFERENCE_REVISION, repair_credit=False,
                  current_qualification="not_checked", source_freshness="not_checked", retry_eligibility="not_checked",
                  unseen_validation="not_established", native_acceptance="not_established",
                  correspondence=dict(status="unproven", declared_by="caller"),
                  value_comparison=dict(status="missing_input", input="independent_ranked_value"))
    try:
        compare(args, report)
    except MissingInput as error:
        report.update(status="missing_input", missing_input=dict(input=error.evidence, reason=str(error)))
    print(json.dumps(report, sort_keys=True, allow_nan=False))
    return 0 if report["status"] == "binding_metadata_consistent" else 3


if __name__ == "__main__":
    raise SystemExit(main())
