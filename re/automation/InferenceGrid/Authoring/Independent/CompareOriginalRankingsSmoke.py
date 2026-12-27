# SPDX-License-Identifier: MIT

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
MATCHED, HELD, LOST, COVERAGE, STRICT, FAULT = [char * 64 for char in "abcdef"]
SOURCES = (MATCHED, HELD, LOST, COVERAGE, STRICT, FAULT)
CLOSE, MOVE, MOVED_TO, SHARED, MASKED, NEW_FAULT = [char * 16 for char in "123456"]
BASELINE_GAPS = {
    MATCHED: [CLOSE, MOVE, SHARED], HELD: [CLOSE], LOST: [CLOSE], COVERAGE: [CLOSE],
    STRICT: [CLOSE], FAULT: [MASKED],
}
AFTER_GAPS = {
    MATCHED: [MOVED_TO, SHARED], HELD: [CLOSE], LOST: [CLOSE], COVERAGE: [CLOSE],
    STRICT: [CLOSE], FAULT: [MASKED],
}


def ranking(assignments, revision):
    parts, groups = {}, {}
    for source, gaps in assignments.items():
        parts[source] = dict(paths=[f"unused/staged/{source}.SLDPRT"], split="discovery" if source == MATCHED
                             else "unregistered", roster=[["feature", "Boss"]], coverage={"features": 1},
                             strict=True, gaps=sorted(gaps))
        for gap in gaps:
            stage = "direction" if gap in (MOVE, MOVED_TO) else f"stage-{gap}"
            group = groups.setdefault(gap, dict(gap=gap, stage=stage, reason=f"reason-{gap}", owner=None,
                                                category="tool_fault" if gap == NEW_FAULT else "format", sources={}))
            group["sources"][source] = dict(features=["feature"], evidence=["synthetic observation"])
    result = dict(schema_version=1, scope="research_only", capture_authorized=False,
                  native_acceptance="not_established", reader_revision=revision, rule_sha256="7" * 64,
                  parts=parts, unavailable={}, ranked=list(groups.values()))
    sync_usable_sources(result)
    return result


def sync_usable_sources(ranking):
    for group in ranking["ranked"]:
        group["usable_sources"] = sorted(source for source in group["sources"]
                                         if ranking["parts"][source]["split"] in ("discovery", "unregistered"))


def set_split(ranking, source, split):
    ranking["parts"][source]["split"] = split
    sync_usable_sources(ranking)


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True) + "\n", encoding="utf-8")
    return path


def invoke(script, output, inputs, code, message=None, pin_overrides=None):
    command = [sys.executable, "-B", str(HERE / script), "--output", str(output)]
    for label, path in inputs.items():
        pin = (pin_overrides or {}).get(label, sha256(path.read_bytes()).hexdigest())
        command.extend(["--" + label, str(path), "--" + label + "-sha256", pin])
    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    assert result.returncode == code, (output.name, result.returncode, result.stdout, result.stderr)
    if code == 2:
        assert message in result.stderr and "Traceback" not in result.stderr, result.stderr
        return
    return json.loads(output.read_bytes())


def run(root):
    batch_data = dict(
        portable_complete=False, native_acceptance="not_established", revision="1" * 40, baseline="2" * 64,
        coverage_sha256="3" * 64, build="synthetic", unqualified=[],
        matched=[dict(source=MATCHED, slot="matched", checkpoint="4" * 64, native="5" * 64, fields={"direction": True})],
        held=[dict(source=HELD, slot="matched", reason="synthetic hold")],
    )
    batch = save(root / "FieldBatch.json", batch_data)
    names = {source: f"originals/{index}.SLDPRT" for index, source in enumerate(SOURCES)}
    roster_data = dict(batch="6" * 24, key="6" * 24, held={}, files={name: source for source, name in names.items()})
    roster = save(root / "Current.json", roster_data)
    baseline = ranking(BASELINE_GAPS, "8" * 40)
    candidate = ranking(AFTER_GAPS, "9" * 40)
    before = save(root / "Before.json", baseline)
    after = save(root / "After.json", candidate)
    joined = root / "Join.json"

    def join(ranking_path, output):
        return invoke("JoinFieldBatch.py", output, {"field-batch": batch, "roster": roster, "ranking": ranking_path}, 3)

    join_report = join(before, joined)
    assert join_report["input_sha256"]["ranking"] == sha256(before.read_bytes()).hexdigest()

    def compare(name, code=0, message=None, join_path=joined, before_path=before, after_path=after,
                batch_path=batch, roster_path=roster, after_roster_path=roster, pin_overrides=None):
        output = root / (name + ".json")
        inputs = {"join": join_path, "field-batch": batch_path, "roster": roster_path,
                  "before": before_path, "after-roster": after_roster_path, "after": after_path}
        result = invoke("CompareOriginalRankings.py", output, inputs, code, message, pin_overrides)
        if code == 2 and name != "Exists":
            assert not output.exists(), output
        return result

    report = compare("Clean")
    assert report["repair_credit"] is False and report["capture_authorized"] is False
    assert report["retry_eligibility"] == "not_checked" and report["unseen_validation"] == "not_established"
    assert report["native_acceptance"] == "not_established" and report["portable_complete"] is False
    assert report["input_sha256"] == {
        label: sha256(path.read_bytes()).hexdigest() for label, path in
        (("join", joined), ("field_batch", batch), ("roster", roster), ("before", before),
         ("after_roster", roster), ("after", after))
    }
    assert report["intake_batch"] == report["after_intake_batch"] == roster_data["batch"]
    assert report["reviewed_roster_sha256"] == dict(before=None, after=None, changed=False)
    assert report["before_reader_revision"] == baseline["reader_revision"]
    assert report["after_reader_revision"] == candidate["reader_revision"]
    result = report["comparison"]
    assert (result["closed"], result["moved"], result["added"], result["refused"]) == (1, 1, 1, 0)
    assert result["parts"].keys() == names.keys()
    assert result["parts"][MATCHED]["closed"] == [CLOSE] and result["parts"][MATCHED]["moved"] == [MOVE]
    assert result["parts"][MATCHED]["added"] == [MOVED_TO]
    assert result["parts"][HELD]["field_join_status"] == "field_batch_held"
    assert result["parts"][LOST]["field_join_status"] == "absent_from_field_batch"
    assert {source: part["original"] for source, part in result["parts"].items()} == names
    compare("Repeat")
    assert (root / "Clean.json").read_bytes() == (root / "Repeat.json").read_bytes()
    unchanged = compare("Unchanged", after_path=before)["comparison"]
    assert all(unchanged[key] == 0 for key in ("closed", "moved", "added", "refused"))

    after_gaps = dict(AFTER_GAPS, **{LOST: [], COVERAGE: [], STRICT: [], FAULT: [NEW_FAULT]})
    regressed = ranking(after_gaps, "9" * 40)
    regressed["parts"][LOST]["roster"] = []
    regressed["parts"][COVERAGE]["coverage"] = {}
    regressed["parts"][STRICT]["strict"] = False
    path = save(root / "RegressedRanking.json", regressed)
    result = compare("Regression", 3, after_path=path)["comparison"]
    assert (result["closed"], result["moved"], result["added"], result["refused"]) == (1, 1, 2, 4)
    for source, reason in ((LOST, "features disappeared"), (COVERAGE, "covered content decreased"),
                           (STRICT, "strict read regressed"), (FAULT, "a new fault can hide findings")):
        part = result["parts"][source]
        assert part["refused"] == reason and part["closed"] == [] and part["original"] == names[source]
        assert part["field_join_status"] == "absent_from_field_batch"
    assert result["parts"][LOST]["lost_features"] == [["feature", "Boss"]]
    assert result["parts"][COVERAGE]["decreased"] == ["features"]
    assert result["parts"][FAULT]["added"] == [NEW_FAULT]

    for label in ("join", "field-batch", "roster", "before", "after-roster", "after"):
        compare(f"BadPin-{label}", 2, f"{label.replace('-', '_')} pin mismatch", pin_overrides={label: "0" * 64})

    reformatted = root / "Reformatted.json"
    reformatted.write_bytes(before.read_bytes() + b"\n")
    mismatch = "JoinFieldBatch report differs from pinned producer inputs"
    compare("WrongBefore", 2, mismatch, before_path=reformatted)

    def wrong_join(name, change):
        altered = deepcopy(join_report)
        change(altered)
        path = save(root / "AdjustedJoin.json", altered)
        compare(name, 2, mismatch, join_path=path)

    wrong_join("WrongReader", lambda data: data.update(reader_revision="0" * 40))
    wrong_join("MissingGap", lambda data: data["gaps_by_source"][MATCHED].remove(CLOSE))
    wrong_join("MissingMembership", lambda data: data["gaps_by_source"].pop(HELD))
    wrong_join("WrongOriginal", lambda data: data["originals"][0].update(source_sha256="0" * 64))
    wrong_join("DuplicateSource",
               lambda data: data["originals"][1].update(source_sha256=data["originals"][0]["source_sha256"]))
    wrong_join("AmbiguousName", lambda data: data["originals"][1].update(original=data["originals"][0]["original"].upper()))
    wrong_join("RenamedOriginal", lambda data: data["originals"][0].update(original="different/part.SLDPRT"))

    def swap_names(data):
        first, second = data["originals"][:2]
        first["original"], second["original"] = second["original"], first["original"]

    wrong_join("SwappedOriginals", swap_names)
    wrong_join("MissingJoinedCheckpoint", lambda data: data["originals"][0]["field_batch"].pop("checkpoint"))
    wrong_join("ForgedNative", lambda data: data["originals"][0]["field_batch"].update(native="0" * 64))
    wrong_join("MissingFieldNames", lambda data: data["originals"][0]["field_batch"].pop("field_names"))
    wrong_join("MissingHoldReason", lambda data: data["originals"][1]["field_batch"].pop("reason"))
    wrong_join("NullJoinedEvidence", lambda data: data["originals"][2].update(field_batch=None))
    wrong_join("WrongBatchMetadata", lambda data: data["field_batch"].update(build="another build"))
    wrong_join("WrongScope", lambda data: data.update(repair_credit=0))

    missing_checkpoint = deepcopy(batch_data)
    del missing_checkpoint["matched"][0]["checkpoint"]
    compare("MissingProducerCheckpoint", 2, "FieldBatch checkpoint", batch_path=save(
        root / "MissingCheckpointBatch.json", missing_checkpoint))

    renamed_roster = deepcopy(roster_data)
    renamed_roster["files"]["renamed/part.SLDPRT"] = renamed_roster["files"].pop(names[MATCHED])
    new_roster_path = save(root / "RenamedRoster.json", renamed_roster)
    compare("RenamedProducerOriginal", 2, mismatch, roster_path=new_roster_path)
    compare("RenamedRetryOriginal", 2, "original filenames or source identities differ",
            after_roster_path=new_roster_path)

    def wrong_after(name, message, change, ranking_data=candidate):
        altered = deepcopy(ranking_data)
        change(altered)
        path = save(root / "AdjustedAfter.json", altered)
        compare(name, 2, message, after_path=path)

    wrong_after("OmittedSource", "stale or incomplete ranked source", lambda data: data["parts"].pop(HELD))
    wrong_after("InsertedSource", "stale or incomplete ranked source",
                lambda data: data["parts"].update({"0" * 64: data["parts"][MATCHED]}))
    wrong_after("WrongPath", "stale ranked path", lambda data: data["parts"][MATCHED].update(paths=["wrong.SLDPRT"]))
    wrong_after("AfterHoldout", "reserved ranking split", lambda data: set_split(data, HELD, "holdout"))
    wrong_after("DifferentSplit", "ranking split differs", lambda data: set_split(data, HELD, "discovery"))
    wrong_after("WrongMembership", "ranked gap inventory differs", lambda data: data["parts"][MATCHED]["gaps"].clear())
    wrong_after("WrongGroup", "invalid ranked gap sources", lambda data: data["ranked"][0]["sources"].update({"0" * 64: {}}))
    wrong_after("NullSourceRecord", "invalid ranked per-source evidence",
                lambda data: data["ranked"][0]["sources"].update({MATCHED: None}))
    wrong_after("NullEvidenceList", "invalid ranked per-source evidence",
                lambda data: data["ranked"][0]["sources"][MATCHED].update(evidence=None))
    wrong_after("NullEvidenceEntry", "invalid ranked per-source evidence",
                lambda data: data["ranked"][0]["sources"][MATCHED]["evidence"].append(None))

    bad_before = deepcopy(baseline)
    bad_before["ranked"][0]["sources"][MATCHED] = None
    bad_before_path = save(root / "BadBeforeEvidence.json", bad_before)
    bad_before_join = root / "BadBeforeEvidenceJoin.json"
    join(bad_before_path, bad_before_join)
    compare("NullBaselineEvidence", 2, "invalid ranked per-source evidence",
            join_path=bad_before_join, before_path=bad_before_path)

    wrong_after("GapIdentityReused", "shared gap descriptions differ",
                lambda data: next(row for row in data["ranked"] if row["gap"] == SHARED).update(reason="changed"))
    wrong_after("WrongRules", "different grouping rules", lambda data: data.update(rule_sha256="0" * 64))
    wrong_after("InvalidStrict", "invalid ranking comparison inputs", lambda data: data["parts"][HELD].update(strict=1))
    def mark_unavailable(data):
        del data["parts"][FAULT]
        data["unavailable"][FAULT] = "synthetic hold"

    wrong_after("Unavailable", "comparison requires complete evidence", mark_unavailable,
                ranking({**AFTER_GAPS, FAULT: []}, "9" * 40))

    reserved_ranking = deepcopy(baseline)
    set_split(reserved_ranking, HELD, "quarantine")
    reserved_before = save(root / "ReservedBefore.json", reserved_ranking)
    reserved_join = root / "ReservedJoin.json"
    assert join(reserved_before, reserved_join)["originals"][1]["status"] == "reserved_split"
    compare("JoinedQuarantine", 2, "reserved JoinFieldBatch split", join_path=reserved_join,
            before_path=reserved_before)

    reviewed_pin = "d" * 64
    reviewed = dict(candidate, reviewed_roster_sha256=reviewed_pin)
    reviewed_after = save(root / "ReviewedAfter.json", reviewed)
    reviewed_roster = dict(roster_data, batch="7" * 24, key="7" * 24, reviewed_roster_sha256=reviewed_pin)
    reviewed_roster_path = save(root / "ReviewedRoster.json", reviewed_roster)
    transitioned = compare("ReviewedRosterChanged", after_path=reviewed_after, after_roster_path=reviewed_roster_path)
    assert transitioned["reviewed_roster_sha256"] == dict(before=None, after=reviewed_pin, changed=True)
    assert transitioned["after_intake_batch"] == reviewed_roster["batch"]
    assert transitioned["comparison"]["closed"] == 1
    compare("UnboundReviewedRoster", 2, "stale or missing reviewed roster pin", after_path=reviewed_after)
    compare("StaleReviewedRanking", 2, "stale or missing reviewed roster pin", after_roster_path=reviewed_roster_path)
    wrong_reviewed_after = save(root / "WrongReviewedAfter.json", dict(reviewed, reviewed_roster_sha256="e" * 64))
    compare("WrongReviewedRoster", 2, "stale or missing reviewed roster pin",
            after_path=wrong_reviewed_after, after_roster_path=reviewed_roster_path)
    stale_batch_roster = save(root / "StaleBatchRoster.json", dict(roster_data, reviewed_roster_sha256=reviewed_pin))
    compare("StaleIntakeBatch", 2, "reviewed roster changed without a new intake batch",
            after_path=reviewed_after, after_roster_path=stale_batch_roster)

    duplicate = root / "Duplicate.json"
    duplicate.write_bytes(b'{"schema_version":1,"schema_version":1}')
    compare("DuplicateKey", 2, "duplicate JSON key", after_path=duplicate)
    nonfinite = root / "Nonfinite.json"
    nonfinite.write_bytes(b'{"value":1e999}')
    compare("NonfiniteValue", 2, "nonfinite JSON value", after_path=nonfinite)
    existing = root / "Exists.json"
    existing.write_bytes(b"keep")
    compare("Exists", 2, "use an unused JSON output path")
    assert existing.read_bytes() == b"keep"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="original-ranking-smoke-") as directory:
        run(Path(directory))
    print("original ranking CLI smoke passed")
