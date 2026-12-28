from hashlib import sha256
from pathlib import PurePosixPath

from AuditAct import require

CAMPAIGN = "re/CadCampaign20261204"
ORACLE = "re/Fusion/LocalOracle"


def prior_evidence(read):
    def evidence(directory, name):
        base = f"{CAMPAIGN}/FusionActTail/{directory}Evidence/"
        receipt = read(base + "Receipt.json")
        key = "facts_sha256" if name == "AdmissionFacts" else "report_sha256"
        read(base + "SourcePins.json", receipt["source_pins_sha256"])
        return read(base + name + ".json", receipt[key])

    original = evidence("", "Report")
    boundary = evidence("OwnerBoundary/", "Report")
    contrast = evidence("NativeContrast/", "ProvisionalReport")
    admission = evidence("Admission/", "AdmissionFacts")
    owners = {c["input_sha256"]: c for c in boundary["cases"]}
    initial = {c["sha256"] for c in original["cases"]}
    exports = {c["input_sha256"]: c for c in contrast["cases"] if c["id"] != "input-original"}
    admitted = {c["sha256"] for c in admission["cases"]}
    require(
        len(initial) == 39 and len(owners) == 44
        and len(admitted) == 5 and admitted == exports.keys() == owners.keys() - initial
        and sum(c["record_owner_closed"] for c in owners.values()) == 37
        and not boundary["tail_semantic_owner_proven"]
        and not contrast["strict_move_edit_qualified"]
        and admission["raw_area_inspection_status"] == "failed"
        and admission["fresh_independent_process_verified"]
        and not admission["act_tail_semantics_qualified"],
        "historical owner, contrast or admission boundary differs",
    )
    for case in admission["cases"]:
        key = case["sha256"]
        owner = owners[key]["owner"]
        act = exports[key]["ACT"]
        require(
            case["exact_input_preserved"] and case["fresh_area_pose_value_verified"]
            and owner["record_owner_closed"] and not owner["tail_semantic_owner_proven"]
            and owner["retained_tail_sha256"] == act["final_tail_sha256"]
            and owner["retained_tail_bytes"] == act["final_tail_bytes"] == 2
            and act["records"][-1]["typed_end"] == 3222 and act["bulk_bytes"] == 3224,
            "contrast measurement does not join its admitted owner",
        )
    storage = "re/CadCampaign20261205/ActStorage/"
    loader = read(storage + "LoaderFacts.json")
    pilot = read(storage + "NativeOutcome.json")
    require(
        loader["Build"] == "2706.1.17" and loader["Remaining"]
        and pilot["removed_bytes"] == 2 and pilot["healthy_controls_equal"]
        and pilot["candidate_equals_original"] and not pilot["production_act_guard_changed"]
        and not pilot["native_conversion_qualified"],
        "loader or single Move pilot boundary differs",
    )
    seeds = read(CAMPAIGN + "/FusionSeedSemantics/InputScope.json")
    edited = {
        row["sha256"] for row in seeds["inputs"]
        if PurePosixPath(row["path"]).name.startswith(("OffsetFace", "Hole", "MirrorBody"))
    }
    require(sha256("\n".join(sorted(edited)).encode()).hexdigest()
            == "e677adf9d64642ef2f2a86970d863894d48583ed8229c791db553f41ceedbbbe",
            "edited archive exclusion roster differs")
    excluded = owners.keys() | edited
    return excluded, {
        "original_archives": len(initial),
        "closed_record_owners": sum(c["record_owner_closed"] for c in owners.values()),
        "owner_refusals": sum(not c["record_owner_closed"] for c in owners.values()),
        "contrast_admission_joins": len(admitted),
        "original_area_failure_preserved": True,
        "edited_archives": len(edited),
        "distinct_excluded": len(excluded),
        "excluded_sha256": sha256("\n".join(sorted(excluded)).encode()).hexdigest(),
    }


def select(read):
    samples = {}
    pairs = []

    def add(key, path, digest):
        require(key not in samples, "duplicate ACT sample key")
        samples[key] = (path, digest)

    verification = read(CAMPAIGN + "/FusionNative/CircularScaleVerification.json")
    require([p["status"] for p in verification["phases"]] == ["complete", "complete"],
            "incomplete driving edit verification")
    for case in verification["cases"]:
        family = case["recipe"]
        baseline, edit = case["files"]
        change, = case["edits"]
        require(all(change[step] == "verified" for step in ("changed", "reopened", "restored")),
                "unverified change, reopen or restore")
        add(family, baseline["path"], baseline["sha256"])
        key = family + "/" + change["parameter"]
        add(key, edit["path"], edit["sha256"])
        pairs.append((family, key))

    for family in ("OffsetStart", "UnequalAxis", "TwoSidedDraft"):
        home = f"re/Fusion/{family}20261127"
        capture = read(home + "/Capture.json")
        require(capture["application"] == "2706.1.17" and not capture["errors"], "failed capture")
        for case in capture["cases"]:
            if case["id"] == "control_before" and family == "OffsetStart":
                foreign, = case["archives"]
                add("Foreign", home + "/Native/" + foreign["file"], foreign["sha256"])
            if case["id"] != "baseline":
                continue
            stages = [row["stage"] for row in case["observations"]]
            for archive in case["archives"]:
                stage = PurePosixPath(archive["file"]).stem.removeprefix("baseline_")
                if stage.startswith("edit_"):
                    position = stages.index(stage)
                    require(stages[position + 1] == stage.replace("edit_", "restore_"),
                            "edit lacks a corresponding restore")
                key = family + "/" + stage
                add(key, home + "/Native/" + archive["file"], archive["sha256"])
                if stage != "baseline":
                    pairs.append((family + "/baseline", key))

    coverage = read(ORACLE + "/ReaderCoverage/NativeAcceptance.json")
    require(coverage["status"] == "accepted" and not coverage["documents_after"], "incomplete controls")
    for case in coverage["cases"]:
        key = case["name"]
        if key not in ("DraftV6", "StripRectangle", "JournalFallback", "AssemblyIds"):
            continue
        control, = (item for item in case["variants"] if item["name"] == "Control")
        require(control["status"] == "accepted", "control resave incomplete")
        add(key, case["source"], control["source_sha256"])
        add(key + "/saved", control["saved"], control["saved_sha256"])
        pairs.append((key, key + "/saved"))

    features = read(ORACLE + "/Features/Capture.json")
    require(features["status"] == "captured", "incomplete feature sequence")
    keys = []
    for sample in features["samples"]:
        key = PurePosixPath(sample["file"]).stem
        add(key, ORACLE + "/Features/" + sample["file"], sample["sha256"])
        keys.append(key)
    require(keys == ["circle_sketch", "extrude_07mm", "extrude_13mm"], "feature sequence differs")
    pairs.extend(zip(keys, keys[1:]))

    links = read(ORACLE + "/LinksConfigs/LinkEvidence.json")
    require(links["runs"]["link_controls"]["status"] == "completed", "incomplete link controls")
    for sequence in (("R4_joint", "R5_saved", "R6_out_of_date", "R7_updated"), ("S0_inserted", "S1_saved")):
        for key in sequence:
            fixture, = (c["fixture"] for c in links["controls"] if c["name"] == key)
            add(key, fixture["path"], fixture["sha256"])
        pairs.extend(zip(sequence, sequence[1:]))
    require({key for pair in pairs for key in pair} == samples.keys() - {"Foreign"},
            "unpaired ACT selection")
    return samples, pairs
