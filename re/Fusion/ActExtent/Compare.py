import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TAIL = ROOT / "re/CadCampaign20261204/FusionActTail"
AUTOMATION = ROOT / "re/automation"
sys.path[:0] = map(str, (HERE, TAIL, TAIL / "OwnerBoundary", AUTOMATION, ROOT / "src"))

from AuditAct import require
from Corpus import git, open_blob_batch, read_pinned_blob, read_tree
from Extents import compare, measure, same_body
from FusionReader import load_manifest, pinned_asset, source_digests, write_private
from InferenceInputs import read_file
from Inputs import prior_evidence, select
from Records import digest
from VerifyOwners import encoded


def sources():
    tools = [
        HERE / "Compare.py", HERE / "Extents.py", HERE / "Inputs.py",
        TAIL / "AuditAct.py", TAIL / "OwnerBoundary/VerifyOwners.py",
        *(AUTOMATION / name for name in (
            "Corpus.py", "Evidence.py", "FusionReader.py", "ReaderEvidence.py",
            "Records.py", "InferenceGrid/CountedText.py", "InferenceInputs.py",
        )),
    ]
    return {
        "revision": git(ROOT, "rev-parse", "HEAD").decode().strip(),
        "sdk_sources_sha256": sha256(json.dumps(source_digests(ROOT), sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "fusion_resources": {
            path.relative_to(ROOT).as_posix(): sha256(path.read_bytes()).hexdigest()
            for package in ("Formats", "adapters")
            for path in (ROOT / "src/convert" / package / "Fusion").rglob("*")
            if path.suffix in (".json", ".xz") and path.is_file()
        },
        "tools": {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in tools},
    }


def forecasts(plan):
    result = {}
    for family, spec in plan["reserved"].items():
        prefix = "" if family == "Subassembly" else family + "/"
        for name in spec["after"]:
            key = prefix + spec["baseline"], prefix + name
            result[key] = {k: spec[k] for k in ("typed_delta_bytes", "physical_delta_bytes", "residual_bytes")}
    require(len(result) == 6, "reserved comparison roster differs")
    return result


def investigate():
    prediction_bytes = read_file(HERE / "Predictions.json", 16384)
    plan = json.loads(prediction_bytes)
    require(sha256(prediction_bytes).hexdigest() == "59eb91577b08999fc6f87755c39561ec44acd178ad00c0ffc90d92e424e2a88a",
            "frozen predictions differ")
    manifest, content = load_manifest(HERE / "Corpus.json")
    require(manifest["source_revision"] == plan["source_revision"], "ACT corpus revision differs")
    entries = read_tree(ROOT, plan["source_revision"])
    evidence = {}

    def read(path, expected=None):
        data = git(ROOT, "cat-file", "blob", entries[path])
        evidence[path] = sha256(data).hexdigest()
        require(expected is None or evidence[path] == expected, "source receipt mismatch for " + path)
        return json.loads(data)

    excluded, prior = prior_evidence(read)
    samples, pairs = select(read)
    require(len(manifest["assets"]) == len(samples) == 37 and len(pairs) == 24,
            "ACT comparison selection differs")
    inputs = {}
    with open_blob_batch(ROOT) as process:
        for key, (path, fingerprint) in samples.items():
            asset = pinned_asset(manifest, entries, path)
            require(asset["sha256"] == fingerprint and fingerprint not in excluded
                    and asset["split"] in ("discovery", "quarantine"), "out-of-scope ACT asset")
            inputs[key] = read_pinned_blob(process, asset)
    require(len({s[1] for s in samples.values()}) == len(samples), "duplicate archive bytes")

    archive_rows, traces = {}, {}
    for key, raw in inputs.items():
        row, trace = measure(raw)
        traces[key] = trace
        archive_rows[key] = {"path": samples[key][0], "trace_sha256": digest(trace), **row}
    foreign = archive_rows["Foreign"]
    baseline = archive_rows["OffsetStart/baseline"]
    require(foreign["bulk_end"] == baseline["bulk_end"]
            and foreign["owner"]["identifier"] == baseline["owner"]["identifier"]
            and foreign["owner"]["target"] == baseline["owner"]["target"] == "Body"
            and not same_body(foreign["owner"], baseline["owner"]),
            "unrelated bodies with matching ACT keys were not distinguished")
    reserved = forecasts(plan)
    comparisons, changes = [], {}
    for pair in pairs:
        row, trace = compare(*pair, inputs, archive_rows, traces)
        forecast = reserved.pop(pair, None)
        row["forecast_matched"] = (
            row["guard_refusal"] is None and all(row[k] == v for k, v in forecast.items())
            if forecast else None
        )
        comparisons.append(row)
        changes[row["after"]] = trace
    require(not reserved and len(changes) == len(pairs), "missing or duplicate comparison")

    guarded = [c for c in comparisons if c["prediction"]]
    totals = {
        "archives": len(inputs),
        "records": sum(r["records"] for r in archive_rows.values()),
        "independently_counted_revision_maps": sum(r["revision_maps"] for r in archive_rows.values()),
        "typed_bytes": sum(r["typed_end"] for r in archive_rows.values()),
        "residual_bytes": sum(r["residual_bytes"] for r in archive_rows.values()),
        "bulk_bytes": sum(r["bulk_end"] for r in archive_rows.values()),
        "archives_with_residual": sum(bool(r["residual_bytes"]) for r in archive_rows.values()),
        "record_owner_refusals": sum("refusal" in r["owner"] for r in archive_rows.values()),
        "graph_contradictions_refused": sum(r["graph_refusals"] for r in archive_rows.values()),
        "comparisons": len(pairs),
        "guarded": len(guarded),
        "record_owner_closed_both": sum(
            all("refusal" not in archive_rows[c[k]]["owner"] for k in ("before", "after"))
            for c in guarded
        ),
        "prediction_matches": sum(c["prediction"]["matches"] for c in guarded),
        "same_body_verified": sum(c["same_body_verified"] for c in guarded),
        "reserved_matches": sum(c["forecast_matched"] is True for c in comparisons),
    }
    counterexamples = {
        "always_fixed": [c["after"] for c in guarded if c["physical_delta_bytes"]],
        "always_truncated": [c["after"] for c in guarded if c["residual_bytes"]],
        "no_floor": [c["after"] for c in guarded if c["prediction"]["without_floor"] != c["residual_bytes"]],
        "name_only": [c["after"] for c in guarded if c["prediction"]["name_only"] != c["residual_bytes"]],
        "prior_suffix": [c["after"] for c in guarded if c["prediction"]["prior_suffix_equal"] is False],
        "changed_final_map_requires_residual": [
            c["after"] for c in guarded if c["final_changed_roles"] and not c["residual_bytes"]
        ],
        "bounded_prediction": [c["after"] for c in guarded if not c["prediction"]["matches"]],
    }
    return {
        "task": plan["task"], "corpus_revision": plan["source_revision"],
        "manifest_sha256": sha256(content).hexdigest(), "predictions_sha256": sha256(prediction_bytes).hexdigest(),
        "source_evidence": evidence, "history_excluded": prior, "totals": totals,
        "foreign_body_pair_refused": True, "counterexamples": counterexamples,
        "archives": archive_rows, "comparisons": comparisons,
        "qualification": {"tail_owner": None, "tail_values": None, "storage_rule_proven": False,
                          "native_acceptance": "not_established", "completed_features": 0},
    }, {"archives": traces, "comparisons": changes}


def main():
    parser = argparse.ArgumentParser(description="Compare ACT record boundaries in the pinned B08 research corpus")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expect", type=Path)
    args = parser.parse_args()
    require(sys.version_info >= (3, 14), "Fusion research requires Python 3.14")
    require(not args.output.exists() and not args.output.is_symlink(), "select an unused output directory")
    identity = sources()
    report, traces = investigate()
    payload = encoded(report)
    if args.expect:
        require(payload == read_file(args.expect, 1024 * 1024), "ACT report differs from expected evidence")
    require(identity == sources(), "source identity changed during ACT comparison")
    detail = encoded(traces)
    receipt = {**identity, "python": sys.version, "report_sha256": sha256(payload).hexdigest(),
               "traces_sha256": sha256(detail).hexdigest(), "expected_verified": bool(args.expect)}
    args.output.mkdir(mode=0o700)
    write_private(args.output / "Traces.json", detail)
    write_private(args.output / "Report.json", payload)
    write_private(args.output / "Receipt.json", encoded(receipt))
    print(json.dumps(report["totals"], sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        print("ACT comparison refused:", error, file=sys.stderr)
        sys.exit(1)
