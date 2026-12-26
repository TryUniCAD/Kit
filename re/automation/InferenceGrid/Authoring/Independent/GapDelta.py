import argparse
import hashlib
import json
import re
from pathlib import Path


TARGET_FIELDS = ("stream", "record_class", "record_schema", "record_start", "stream_offset")
MAX_JSON = 256 * 1024


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def distinct(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key {key}")
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def digest(value, digits=64):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{digits}}}", value) is not None


def read_evidence(path, expected=None):
    require(path.resolve() == path and path.is_file(), f"missing or redirected file: {path.name}")
    with path.open("rb") as source:
        payload = source.read(MAX_JSON + 1)
    require(len(payload) <= MAX_JSON, f"evidence exceeds size limit: {path.name}")
    checksum = hashlib.sha256(payload).hexdigest()
    require(expected is None or checksum == expected, f"baseline hash changed: {path.name}")
    data = json.loads(payload, object_pairs_hook=distinct, parse_constant=invalid_constant)
    require(isinstance(data, dict), f"expected JSON object: {path.name}")
    return data, checksum


def name(value):
    return isinstance(value, str) and bool(value.strip())


def indexed(rows, key, label):
    require(isinstance(rows, list) and rows, f"{label}: empty or invalid roster")
    result = {}
    for row in rows:
        identity = row[key]
        require(name(identity) and identity not in result, f"{label}: invalid or duplicate {key}")
        result[identity] = row
    return result


def parent_set(row, field, label):
    names = row[field]
    require(isinstance(names, list) and all(map(name, names)), f"{label}: invalid {field}")
    unique = set(names)
    require(len(unique) == len(names), f"{label}: duplicate {field}")
    return unique


def parent_errors(row, label):
    native = parent_set(row, "native", label)
    decoded = parent_set(row, "decoded", label)
    planes = parent_set(row, "native_plane_parents", label)
    missing = parent_set(row, "missing", label)
    extra = parent_set(row, "extra", label)
    require(missing == native - decoded and extra == decoded - native,
            f"{label}: inconsistent missing/extra evidence")
    require(planes <= native and type(row["suppressed"]) is bool,
            f"{label}: invalid native plane or suppression")
    for field in ("plane", "support_source"):
        require(row[field] is None or isinstance(row[field], str), f"{label}: invalid {field}")
    direct = row["direct_plane_consistent"]
    require(direct is None or type(direct) is bool, f"{label}: invalid direct plane check")
    require(direct is not True or row["plane"] in planes, f"{label}: inconsistent direct plane check")
    return missing, extra


def edge_delta(before, after, label, regressions):
    previous = indexed(before, "profile_id", label)
    current = indexed(after, "profile_id", label)
    require(previous.keys() == current.keys(), f"{label}: profile roster changed")
    improvements = []
    fixed = ("profile", "suppressed", "native", "native_plane_parents")
    for profile_id, old in previous.items():
        new = current[profile_id]
        location = f"{label}/{profile_id}"
        require(name(old["profile"]), f"{location}: invalid profile name")
        old_missing, old_extra = parent_errors(old, location)
        missing, extra = parent_errors(new, location)
        require(all(new[key] == old[key] for key in fixed), f"{location}: native profile evidence changed")
        if missing - old_missing or extra - old_extra:
            regressions.append(f"{location}: parent roster regressed")
        elif missing < old_missing or extra < old_extra:
            improvements.append({
                "profile": old["profile"],
                "missing_removed": sorted(old_missing - missing),
                "extra_removed": sorted(old_extra - extra),
                "exact_now": not (missing or extra),
            })
        guards = ("plane", "support_source", "direct_plane_consistent")
        if any(new[key] != old[key] for key in guards):
            regressions.append(f"{location}: plane/support guard changed")
    return len(previous), improvements


def body_roster(directory, pins):
    require(directory.resolve() == directory and directory.is_dir(), "missing or redirected body directory")
    expected = {f"{pin}.json" for pin in pins}
    for path in directory.iterdir():
        require(path.name in expected, "body proof roster changed")
        expected.remove(path.name)
    require(not expected, "body proof roster changed")


def integer(field, minimum=0):
    return type(field) is int and field >= minimum


def target_key(row, label):
    require(name(row["stream"]) and name(row["record_class"])
            and all(integer(row[key]) for key in TARGET_FIELDS[2:])
            and row["record_start"] <= row["stream_offset"], f"{label}: invalid record target")
    return tuple(row[key] for key in TARGET_FIELDS)


def returned(attempt):
    return (
        attempt["same_stream"] and attempt["outcome"] == "return"
        and attempt["end"] > attempt["stream_offset"] and attempt["fields"] > 0
    )


def trace_rows(rows, target, label):
    require(isinstance(rows, list) and rows, f"{label}: empty trace roster")
    for row in rows:
        key = target_key(row, label)
        require(target is None or key == target, f"{label}: wrong trace target")
        require(integer(row["end"]) and integer(row["fields"])
                and type(row["same_stream"]) is bool
                and row["outcome"] in ("return", "unwind"), f"{label}: invalid trace row")
    return sum(map(returned, rows))


def body_state(proof, target, label):
    attempts = proof["attempts"]
    controls = proof["completed_controls"]
    completed = trace_rows(attempts, target, label)
    require(trace_rows(controls, None, label) == len(controls), f"{label}: failed sampled body control")
    require(integer(proof["control_count"], len(controls)) and
            integer(proof["calls"], proof["control_count"] + len(attempts)),
            f"{label}: invalid call/control accounting")
    closed = completed == len(attempts)
    require(proof["closed"] is closed, f"{label}: claimed closure disagrees with trace")
    return {"closed": closed, "completed_attempts": completed, "attempts": len(attempts),
            "controls": proof["control_count"], "calls": proof["calls"]}


def attempt_delta(before, after, label, regressions):
    require(len(before) == len(after), f"{label}: target attempt roster changed")
    improved = []
    for index, (old, new) in enumerate(zip(before, after, strict=True), start=1):
        if (returned(old) and not returned(new)) or (
            old["same_stream"] and (not new["same_stream"]
                                    or new["end"] < old["end"] or new["fields"] < old["fields"])
        ):
            regressions.append(f"{label}: body attempt {index} regressed")
        if not returned(old):
            improved.append(returned(new) and new["fields"] > old["fields"])
    return bool(improved) and all(improved)


def body_delta(baseline, candidate, proof_sha, pin, job, gap, readers, documents, regressions):
    label = f"{job}/{pin}"
    old, baseline_digest = read_evidence(baseline / f"{pin}.json", proof_sha)
    new, candidate_digest = read_evidence(candidate / f"{pin}.json")
    for proof, reader in zip((old, new), readers, strict=True):
        require((proof["pin"], proof["job"], proof["gap"], proof["reader"]) == (pin, job, gap, reader),
                f"{label}: body proof identity mismatch")
        require(digest(proof["report"]), f"{label}: invalid trace report digest")

    old_target, new_target = old["target"], new["target"]
    target = target_key(old_target, label)
    require(target == target_key(new_target, label)
            and integer(old_target["offset"]) and integer(new_target["offset"])
            and old_target["offset"] == new_target["offset"], f"{label}: pinned body target changed")
    before = body_state(old, target, label)
    after = body_state(new, target, label)
    if after["controls"] < before["controls"] or old["completed_controls"] != new["completed_controls"]:
        regressions.append(f"{label}: sampled body controls changed or coverage decreased")
    if after["calls"] < before["calls"]:
        regressions.append(f"{label}: body call coverage decreased")
    changed_typed = attempt_delta(old["attempts"], new["attempts"], label, regressions)
    if old["attempts"] != new["attempts"]:
        require(old["report"] != new["report"], f"{label}: changed trace reused baseline report digest")
        require(readers[0] != readers[1], f"{label}: changed trace reused baseline reader")
    return {
        "target": {field: old_target[field] for field in (*TARGET_FIELDS, "offset")},
        "before": before,
        "after": after,
        "target_closed": not before["closed"] and after["closed"] and changed_typed
                         and documents[0] != documents[1],
        "changed_typed_fields": changed_typed,
        "baseline_proof_sha256": baseline_digest,
        "candidate_proof_sha256": candidate_digest,
        "baseline_report_sha256": old["report"],
        "candidate_report_sha256": new["report"],
    }


def compare_job(job, old, new, baseline, candidate, pins, readers, roster, regressions):
    gap = old["gap"]
    require(name(gap) and name(old["receipt"]) and (gap, old["receipt"]) == (new["gap"], new["receipt"]),
            f"{job}: gap or receipt changed")
    previous = indexed(old["archives"], "file", job)
    current = indexed(new["archives"], "file", job)
    require(len(previous) == 2 and previous.keys() == current.keys(), f"{job}: paired archive roster changed")
    saves = {}
    for file, prior in previous.items():
        present = current[file]
        pin = prior["source"]
        require(digest(pin) and pin in pins and pin not in roster and present["source"] == pin,
                f"{file}: source pin changed, repeated, or absent from baseline pins")
        documents = (prior["document"], present["document"])
        require(all(map(digest, documents)), f"{file}: invalid decoded document digest")
        roster.add(pin)
        count, improvements = edge_delta(prior["checks"], present["checks"], file, regressions)
        saves[file] = {
            "source_sha256": pin,
            "profiles_checked": count,
            "parent_improvements": improvements,
            "body": body_delta(baseline, candidate, pins[pin], pin, job, gap, readers, documents, regressions),
        }
    return saves


def compare(baseline, candidate, pin_path, selected_gap):
    pins, pins_digest = read_evidence(pin_path)
    require(type(pins["version"]) is int and pins["version"] == 1, "unsupported baseline pin version")
    comparison_pin = pins["comparison_sha256"]
    body_pins = pins["body_sha256"]
    require(digest(comparison_pin) and isinstance(body_pins, dict) and body_pins
            and all(digest(key) and digest(value) for key, value in body_pins.items()),
            "invalid baseline pins")
    before, baseline_digest = read_evidence(baseline / "Comparison.json", comparison_pin)
    after, candidate_digest = read_evidence(candidate / "Comparison.json")
    readers = (before["reader"], after["reader"])
    require(all(digest(reader, 40) for reader in readers), "invalid reader revision")
    require(before["acceptance"] is False and after["acceptance"] is False,
            "bundles must contain offline evidence")
    require(digest(before["index"]) and before["index"] == after["index"], "source index changed")
    previous, current = before["results"], after["results"]
    require(isinstance(previous, dict) and previous and isinstance(current, dict)
            and previous.keys() == current.keys(), "gap/job roster changed")

    old_bodies, new_bodies = baseline / "BodyProof", candidate / "BodyProof"
    body_roster(old_bodies, body_pins)
    body_roster(new_bodies, body_pins)
    regressions = []
    gaps = {}
    roster = set()
    for job, old in previous.items():
        gap = old["gap"]
        require(name(job) and name(gap) and gap not in gaps, "invalid or repeated gap/job identity")
        saves = compare_job(job, old, current[job], old_bodies, new_bodies, body_pins, readers, roster, regressions)
        closed = sum(save["body"]["target_closed"] for save in saves.values())
        gaps[gap] = {"job": job, "saves": saves, "targets_closed": closed, "paired_target_closed": closed == len(saves)}

    require(roster == body_pins.keys(), "comparison and body coverage differ")
    require(selected_gap in gaps, "unknown gap")
    return {
        "scope": "offline_body_record_diagnostic",
        "acceptance": False,
        "selected_gap": selected_gap,
        "diagnostic_pass": gaps[selected_gap]["paired_target_closed"] and not regressions,
        "regressions": regressions,
        "baseline_pins_sha256": pins_digest,
        "baseline_comparison_sha256": baseline_digest,
        "candidate_comparison_sha256": candidate_digest,
        "source_index_sha256": before["index"],
        "reader_before": readers[0],
        "reader_after": readers[1],
        "gaps": gaps,
    }


def main():
    parser = argparse.ArgumentParser(description="Diagnose a pinned original body-record gap from offline JSON.")
    parser.add_argument("--baseline", required=True, type=Path, help="Frozen baseline bundle directory")
    parser.add_argument("--candidate", required=True, type=Path, help="Candidate bundle directory")
    parser.add_argument("--baseline-pins", required=True, type=Path, help="Trusted baseline hash manifest")
    parser.add_argument("--gap", required=True, help="Exact gap ID to diagnose")
    args = parser.parse_args()
    try:
        result = compare(args.baseline.absolute(), args.candidate.absolute(), args.baseline_pins.absolute(), args.gap)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, RuntimeError) as error:
        print(json.dumps({"acceptance": False, "diagnostic_pass": False, "error": str(error)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["diagnostic_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
