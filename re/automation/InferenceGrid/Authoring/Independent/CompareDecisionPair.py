import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate json key")
        result[key] = value
    return result


def load(path, pin):
    require(re.fullmatch(r"[0-9a-f]{64}", pin) is not None, "invalid sha256 pin")
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), "input must be a regular file")
    with path.open("rb") as stream:
        raw = stream.read(16 * 1024 * 1024 + 1)
    require(
        len(raw) <= 16 * 1024 * 1024 and hashlib.sha256(raw).hexdigest() == pin,
        "input pin mismatch or size limit",
    )
    return json.loads(
        raw, object_pairs_hook=unique, parse_constant=lambda _: require(False, "nonfinite number")
    )


def check_sources(decision, expected):
    sources = decision.get("sources")
    if decision["decision"] != "read_folder_record":
        require(sources == expected, "decision source roster mismatch")
        return

    require(isinstance(sources, list) and sources == sorted(set(sources)), "invalid folder sources")
    records = decision["finding"].get("records")
    require(isinstance(records, list) and all(isinstance(row, dict) for row in records)
            and {row.get("sha256") for row in records} == set(sources),
            "folder records disagree with contributing sources")
    refused = decision["refused"]
    if refused:
        require(decision["status"] == "unresolved", "partial folder decision must stay unresolved")
    missing = []
    for row in refused:
        require(isinstance(row, dict) and isinstance(row.get("reason"), str) and row["reason"].strip(),
                "invalid folder refusal")
        missing.append(row.get("sha256"))
    require(sources or any(isinstance(row.get("error"), str) and row["error"].strip() for row in refused),
            "folder decision lacks a read or a reader failure")
    require(sorted(sources + missing) == expected, "incomplete or overlapping folder source roster")


def validate(decision, manifest, result, decision_pin):
    require(
        isinstance(decision, dict) and isinstance(manifest, dict) and isinstance(result, dict),
        "expected objects",
    )
    require(
        all(
            isinstance(manifest.get(k), str) and re.fullmatch(r"[0-9a-f]{64}", manifest[k])
            for k in ("fingerprint", "dependencies")
        ),
        "invalid scheduling digests",
    )
    basis = manifest["basis"]
    require(
        isinstance(basis, dict)
        and set(basis)
        >= {
            "gap",
            "decision",
            "recipe",
            "phase",
            "reader_revision",
            "rule_sha256",
            "sources",
            "experiment",
            "worker",
            "evidence",
        },
        "invalid job basis",
    )
    require(
        not (
            set(basis)
            - {
                "gap",
                "decision",
                "recipe",
                "phase",
                "reader_revision",
                "rule_sha256",
                "sources",
                "experiment",
                "worker",
                "evidence",
                "rerun",
                "returned",
            }
        ),
        "unexpected basis field",
    )
    require(
        basis["phase"] is None
        and basis["worker"] == digest([manifest["fingerprint"], manifest["dependencies"]]),
        "worker dependency pin mismatch",
    )
    require(
        all(re.fullmatch(r"[0-9a-f]{64}", basis[k] or "") for k in ("worker", "experiment", "evidence")),
        "invalid identity digest",
    )
    require(
        isinstance(basis["sources"], list)
        and basis["sources"]
        and basis["sources"] == sorted(set(basis["sources"]))
        and all(isinstance(s, str) and re.fullmatch(r"[0-9a-f]{64}", s) for s in basis["sources"]),
        "invalid source roster",
    )
    require(re.fullmatch(r"[0-9a-f]{40}", basis["reader_revision"]), "invalid reader revision")
    job = "gap-" + digest(basis)
    require(manifest["job"] == job and result.get("job") == job, "job identity mismatch")
    require(
        result.get("outcome") in ("completed", "waiting_evidence")
        and isinstance(result.get("evidence"), list),
        "invalid worker result",
    )
    require(
        [
            row.get("sha256")
            for row in result["evidence"]
            if isinstance(row, dict) and Path(row.get("path", "")).name == "Decision.json"
        ]
        == [decision_pin],
        "result does not bind decision",
    )
    require(
        type(decision.get("schema_version")) is int
        and decision.get("schema_version") == 1
        and decision.get("capture_authorized") is False
        and decision.get("native_acceptance") == "not_established",
        "not diagnostic decision",
    )
    require(
        all(decision.get(k) == basis[k] for k in ("gap", "decision", "reader_revision")),
        "decision identity or source roster mismatch",
    )
    require(
        decision.get("gap_status") in ("open", "set_aside")
        and decision.get("status") in ("unresolved", "resolved", "request", "draft", "unused")
        and isinstance(decision.get("finding"), dict)
        and isinstance(decision.get("refused"), list)
        and isinstance(decision.get("tools"), dict)
        and isinstance(decision.get("captures"), list),
        "invalid decision fields",
    )
    require(
        (decision["status"] == "unused") == (decision["gap_status"] == "set_aside"),
        "inconsistent gap status",
    )
    require(
        result["outcome"] == ("waiting_evidence" if decision["status"] == "unresolved" else "completed"),
        "worker outcome inconsistent",
    )
    check_sources(decision, basis["sources"])
    return basis


def compare_refusal_diagnostics(before, after):
    before_pins = {row["sha256"]: digest(row) for row in before}
    after_pins = {row["sha256"]: digest(row) for row in after}
    return {
        source: {"before_sha256": before_pins.get(source), "after_sha256": after_pins.get(source)}
        for source in sorted(before_pins.keys() | after_pins.keys())
        if before_pins.get(source) != after_pins.get(source)
    }


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for side in ("before", "after"):
        for kind in ("decision", "manifest", "result"):
            parser.add_argument("--" + side + "-" + kind, required=True)
            parser.add_argument("--" + side + "-" + kind + "-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = vars(parser.parse_args())
    data = {}
    for side in ("before", "after"):
        data[side] = {
            kind: load(args[side + "_" + kind], args[side + "_" + kind + "_sha256"])
            for kind in ("decision", "manifest", "result")
        }
    bases = [
        validate(data[s]["decision"], data[s]["manifest"], data[s]["result"], args[s + "_decision_sha256"])
        for s in ("before", "after")
    ]
    left, right = bases
    require(
        {k: v for k, v in left.items() if k not in ("worker", "rerun")}
        == {k: v for k, v in right.items() if k not in ("worker", "rerun")},
        "logical job identity changed",
    )
    require(left["worker"] != right["worker"], "worker dependencies must be distinct")
    require(data["before"]["manifest"]["fingerprint"] != data["after"]["manifest"]["fingerprint"],
            "worker fingerprints must be distinct")
    a, b = data["before"]["decision"], data["after"]["decision"]
    require(a["stage"] == b["stage"] and a["owner"] == b["owner"], "stage or owner changed")
    report = {
        "schema_version": 1,
        "scope": "offline_diagnostic_comparison_only",
        "job_ids": [data[s]["manifest"]["job"] for s in ("before", "after")],
        "logical_basis": {k: v for k, v in left.items() if k not in ("worker", "rerun")},
        "worker_pins": [left["worker"], right["worker"]],
        "input_pins": {
            side + "_" + kind: args[side + "_" + kind + "_sha256"]
            for side in ("before", "after")
            for kind in ("decision", "manifest", "result")
        },
        "observed": {
            "status": [a["status"], b["status"]],
            "gap_status": [a["gap_status"], b["gap_status"]],
            "finding_changed": digest(a["finding"]) != digest(b["finding"]),
            "finding_sha256": [digest(a["finding"]), digest(b["finding"])],
            "sources": [a["sources"], b["sources"]],
            "refused": [a["refused"], b["refused"]],
            "captures": [a["captures"], b["captures"]],
            "captures_changed": a["captures"] != b["captures"],
            "tools_changed": a["tools"] != b["tools"],
            "summary": [a["summary"], b["summary"]],
        },
        "repair_credit": False,
        "closure_established": False,
        "capture_authorized": False,
        "native_acceptance": "not_established",
        "limitations": "Pinned metadata and caller-supplied identity attestations only; no source bytes, execution provenance, freshness, rule validity, held-out validation or native acceptance verified. A changed finding or resolved diagnostic is not gap closure.",
    }
    if a["decision"] == "read_folder_record":
        refusal_changes = compare_refusal_diagnostics(a["refused"], b["refused"])
        report["observed"]["refusal_diagnostics_changed"] = bool(refusal_changes)
        report["observed"]["refusal_diagnostic_changes"] = refusal_changes
    for side in ("before", "after"):
        for kind in ("decision", "manifest", "result"):
            load(args[side + "_" + kind], args[side + "_" + kind + "_sha256"])
    output = Path(args["output"])
    raw = (
        json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8")
        + b"\n"
    )
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print("published diagnostic comparison; no closure or repair credit")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        print("refused: " + str(error), file=sys.stderr)
        sys.exit(2)
