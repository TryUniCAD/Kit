import json
from pathlib import Path
from tempfile import TemporaryDirectory

from CatalogueReplay import capture_inputs, sha256
from CodecPatch import snapshot
from CodecPromotion.Qualification import run_probe
from GapRepair.Groups import findings, witnesses
from InferenceGrid.Authoring.DecodeCapture import DecodeCapture
from ReaderEvidence import reader_evidence


def compare(key, before, baseline, candidate, bound):
    if isinstance(candidate, dict) and set(candidate) == {"error"}:
        return {"matched_offline": False, "reader_error": candidate["error"]}
    if (
        not isinstance(candidate, dict) or candidate.get("$type") != "CadDocument"
        or not isinstance(candidate.get("source"), dict)
        or candidate["source"].get("sha256") != bound["source_sha256"]
        or baseline and candidate.get("source") != baseline.get("source")
    ):
        return {"matched_offline": False, "reader_error": "invalid_document_identity"}
    try:
        evidence = reader_evidence(candidate, native_evidence=bound)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return {"matched_offline": False, "reader_error": "invalid_document_structure"}
    after = {"status": "unresolved", "unresolved": evidence["unresolved"],
             "native_source_evidence": evidence["native_source_evidence"]}
    original = findings(before, baseline)
    revised = findings(after, candidate)
    regressions = [
        gap for gap, (_, paths) in revised.items()
        if len(paths) > len(original.get(gap, ({}, []))[1]) and baseline
    ]
    if not baseline:
        regressions.extend(
            gap for gap, (rule, _) in revised.items()
            if rule["reason"] in {"native_source_comparison_mismatch", "uninterpreted_native_code"}
        )
    lost = witnesses(before) - witnesses(after)
    rule, paths = original[key]
    matches = {
        row["path"] for row in evidence["native_source_evidence"]["comparisons"]
        if row["status"] == "matched" and row["scope"] != "reader_name_presence_only"
    }
    corroborated = (
        bound["independent"] and rule["reason"] == "native_source_comparison_mismatch"
        and set(paths) <= matches
    )
    return {
        "target_before": len(original[key][1]), "target_after": len(revised.get(key, ({}, []))[1]),
        "new_or_increased_gaps": sorted(regressions), "lost_native_matches": sum(lost.values()),
        "candidate_sha256": sha256(json.dumps(candidate, sort_keys=True).encode()),
        "independent_target_match": corroborated,
        "matched_offline": key not in revised and not regressions and not lost,
    }


def verify_group(key, group, cases, store, replacements, image, base, stop):
    probe = Path(__file__).with_name("ReadSaved.py").resolve()
    outcomes = []
    with TemporaryDirectory() as temporary:
        folder = Path(temporary)
        tree = folder / "sdk"
        tree.mkdir()
        snapshot(tree, base)
        for module, content in replacements.items():
            (tree / module).write_text(content, encoding="utf-8", newline="\n")
        sample = folder / "source.SLDPRT"
        control = None
        ordered = dict(group["cases"]) | {identity: [] for identity in cases if identity not in group["cases"]}
        for identity, members in ordered.items():
            if not members and control is not None:
                continue
            _, _, _, sources, bounds, _, _ = capture_inputs(cases[identity], store)
            for entry in members:
                if stop():
                    raise InterruptedError("offline replay paused")
                name = entry["file"]
                raw, bound = sources[name], bounds[name]
                if sha256(raw) != entry["sha256"]:
                    raise ValueError("saved source changed since grouping")
                old, neutral = DecodeCapture(raw, "solidworks", name, bound)
                sample.write_bytes(raw)
                sample.chmod(0o644)
                output = run_probe(tree, sample, image, tree, probe, [], 64 * 1024 * 1024)
                outcome = compare(key, old, json.loads(neutral) if neutral else {}, json.loads(output), bound)
                outcomes.append({"case": identity, "source_sha256": entry["sha256"], **outcome})
            if control is not None:
                continue
            member_names = {entry["file"] for entry in members}
            for name in sorted(sources.keys() - member_names):
                if stop():
                    raise InterruptedError("offline replay paused")
                raw, bound = sources[name], bounds[name]
                result, neutral = DecodeCapture(raw, "solidworks", name, bound)
                if neutral is None or not witnesses(result):
                    continue
                baseline = json.loads(neutral)
                if key in findings(result, baseline):
                    continue
                sample.write_bytes(raw)
                sample.chmod(0o644)
                output = run_probe(tree, sample, image, tree, probe, [], 64 * 1024 * 1024)
                control = {"case": identity, "source_sha256": bound["source_sha256"],
                           "unchanged": json.loads(output) == baseline}
                break
    if any(not item["matched_offline"] for item in outcomes) or control and not control["unchanged"]:
        status = "refuted"
    elif control and all(item["independent_target_match"] for item in outcomes):
        status = "offline_candidate"
    else:
        status = "needs_evidence"
    return {"status": status, "archives": outcomes, "control": control,
            "native_acceptance": "not_established", "portable_complete": False}
