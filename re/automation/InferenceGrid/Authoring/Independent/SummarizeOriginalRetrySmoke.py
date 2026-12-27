# SPDX-License-Identifier: MIT

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
FIRST, SECOND, UNRELATED = [digit * 64 for digit in "abc"]
CLOSED, MOVED, ADDED, UNRELATED_GAP = [digit * 16 for digit in "1234"]
VALIDATION, RULE = "d" * 64, "e" * 64
DEPTH = "2.5000000000000000001"
SLOT = "synthetic/slot"


def save(root, name, data):
    path = root / f"{name}.json"
    payload = json.dumps(data, sort_keys=True, allow_nan=False)
    path.write_text(payload.replace('"DECIMAL_LITERAL"', DEPTH) + "\n", encoding="utf-8")
    return path


def pin(path):
    return sha256(path.read_bytes()).hexdigest()


def pinned_args(files):
    return [arg for label, path in files.items() for arg in (f"--{label}", str(path), f"--{label}-sha256", pin(path))]


def invoke(script, args, expected, diagnostic=""):
    result = subprocess.run(
        [sys.executable, "-B", str(HERE / script), *args],
        capture_output=True, text=True, timeout=30, check=False,
    )
    assert result.returncode == expected, (script, result.returncode, result.stdout, result.stderr)
    assert diagnostic in result.stderr and "Traceback" not in result.stderr, result.stderr


def ranking(revision, assignments, *, regression=False):
    parts, groups = {}, {}
    for source, gaps in assignments.items():
        parts[source] = dict(
            paths=[f"never-open/{source}.SLDPRT"],
            split="discovery" if source == FIRST else "unregistered",
            roster=[["SYNTHETIC_FEATURE_LABEL", "Boss"]],
            coverage={"features": 1},
            strict=True,
            gaps=sorted(gaps),
        )
        for gap in gaps:
            stage = "direction" if gap in (MOVED, ADDED) else f"stage-{gap}"
            group = groups.setdefault(
                gap, dict(gap=gap, stage=stage, owner=None, reason="SYNTHETIC_GAP_DETAIL", category="format", sources={})
            )
            group["sources"][source] = dict(features=["SYNTHETIC_FEATURE_LABEL"], evidence=["SYNTHETIC_EVIDENCE"])
    for group in groups.values():
        group["usable_sources"] = sorted(group["sources"])
    if regression:
        parts[UNRELATED].update(roster=[], coverage={})
    return dict(schema_version=1, scope="research_only", capture_authorized=False, native_acceptance="not_established",
                reader_revision=revision, rule_sha256="7" * 64, parts=parts, unavailable={}, ranked=list(groups.values()))


def receipt_args(source, path, slot=SLOT, expected=None):
    return ["--receipt", source, slot, str(path), expected or pin(path), VALIDATION, RULE]


def run(root):
    revision, baseline, build = "8" * 40, "9" * 64, "synthetic-build"
    fields = dict(depth="DECIMAL_LITERAL", signed_zero=-0.0, marker="SYNTHETIC_FIELD_VALUE")
    matched = [dict(source=source, slot=SLOT, checkpoint="0" * 64, native="1" * 64, fields=fields)
               for source in (FIRST, SECOND)]
    batch = save(root, "FieldBatch", dict(
        revision=revision, baseline=baseline, build=build, coverage_sha256="2" * 64, unqualified=[],
        matched=matched, held=[], portable_complete=False, native_acceptance="not_established",
    ))
    names = {source: f"originals/{i}.SLDPRT" for i, source in enumerate((FIRST, SECOND, UNRELATED), 1)}
    roster = save(root, "Current", dict(batch="3" * 24, key="3" * 24, held={},
                                       files={name: source for source, name in names.items()}))
    before = save(root, "Before", ranking("4" * 40, {FIRST: [CLOSED, MOVED], SECOND: [], UNRELATED: [UNRELATED_GAP]}))
    after = save(root, "After", ranking("5" * 40, {FIRST: [ADDED], SECOND: [], UNRELATED: [UNRELATED_GAP]}))
    regressed = save(root, "Regressed", ranking("6" * 40, {FIRST: [ADDED], SECOND: [], UNRELATED: []}, regression=True))
    joined = root / "Join.json"
    invoke("JoinFieldBatch.py", [*pinned_args({"field-batch": batch, "roster": roster, "ranking": before}),
                                "--output", str(joined)], 3)

    receipts = {
        source: save(root, f"Receipt{i}", dict(
            source=source, slot=SLOT, revision=revision, baseline=baseline, build=build, fields=fields, rule=RULE,
            validation_sha256=VALIDATION, independent_cases=2, scope="registered_fields_only",
            portable_complete=False, native_acceptance="not_established",
        ))
        for i, source in enumerate((FIRST, SECOND), 1)
    }
    inputs = {"join": joined, "field-batch": batch, "roster": roster, "before": before, "after-roster": roster, "after": after}

    def summarize(name, args, expected=3, diagnostic="", after_path=after):
        output = root / f"{name}.json"
        invoke("SummarizeOriginalRetry.py",
               [*pinned_args(dict(inputs, after=after_path)), *args, "--output", str(output)], expected, diagnostic)
        return output

    first, second = (receipt_args(source, receipts[source]) for source in (FIRST, SECOND))
    output = summarize("Clean", first + second)
    report = json.loads(output.read_bytes())
    assert report["status"] == "pending" and report["repair_credit"] is False
    assert report["capture_authorized"] is False and report["portable_complete"] is False
    assert report["unseen_validation"] == report["native_acceptance"] == "not_established"
    assert report["retry_eligibility"] == report["current_qualification"] == "not_checked"
    assert report["input_sha256"] == {label.replace("-", "_"): pin(path) for label, path in inputs.items()}
    assert report["before_reader_revision"] == "4" * 40 and report["after_reader_revision"] == "5" * 40
    assert report["cohort_added_gaps"] == {FIRST: [ADDED]}
    assert report["field_batch_revision"] == revision and report["cohort_regressions"] == {}
    assert report["originals"].keys() == receipts.keys()
    assert report["originals"][FIRST] == dict(
        original=names[FIRST], split="discovery", slot=SLOT, receipt_sha256=pin(receipts[FIRST]),
        validation_sha256=VALIDATION, rule_sha256=RULE, receipt_comparison="exact_match",
        ranking=dict(before=[CLOSED, MOVED], after=[ADDED], closed=[CLOSED], moved=[MOVED], added=[ADDED], refused=None),
    )
    assert report["originals"][SECOND]["receipt_sha256"] == pin(receipts[SECOND])
    assert report["originals"][SECOND]["ranking"] == dict(before=[], after=[], closed=[], moved=[], added=[], refused=None)
    assert summarize("Repeat", second + first).read_bytes() == output.read_bytes()

    output = summarize("Regression", first, after_path=regressed)
    report = json.loads(output.read_bytes())
    assert report["status"] == "pending" and report["repair_credit"] is False
    assert report["originals"].keys() == {FIRST}
    assert report["originals"][FIRST]["ranking"]["closed"] == [CLOSED]
    assert report["cohort_ranking_counts"] == dict(closed=1, moved=1, added=1, refused=1)
    assert report["cohort_regressions"] == {UNRELATED: dict(
        original=names[UNRELATED], reason="features disappeared", receipt_compared=False, lost_feature_count=1,
        decreased_coverage_kinds=["features"], added_gaps=[],
    )}
    for secret in (DEPTH, "SYNTHETIC_", "never-open/", '"fields"', '"signed_zero"'):
        assert secret not in output.read_text(encoding="utf-8"), secret

    occupied = root / "Occupied.json"
    occupied.write_bytes(b"existing private output\n")
    summarize("Occupied", first, 2, "unused JSON output path")
    assert occupied.read_bytes() == b"existing private output\n"

    for name, args, diagnostic in (
        ("WrongSource", receipt_args(FIRST, receipts[SECOND]), "source differs from the requested original"),
        ("WrongSlot", receipt_args(FIRST, receipts[FIRST], "synthetic/wrong-slot"), "slot differs from the requested slot"),
        ("DuplicateSource", first + first, "more than one receipt supplied for a source"),
        ("WrongPin", receipt_args(FIRST, receipts[FIRST], expected="f" * 64), "receipt pin mismatch"),
    ):
        assert not summarize(name, args, 2, diagnostic).exists()

    payload = receipts[FIRST].read_text(encoding="utf-8")
    for name, old, new in (("Precision", DEPTH, "2.5000000000000000002"), ("SignedZero", "-0.0", "0.0")):
        wrong = root / f"Receipt{name}.json"
        assert old in payload
        wrong.write_text(payload.replace(old, new), encoding="utf-8")
        assert not summarize(name, receipt_args(FIRST, wrong), 2, "field names, values or types differ").exists()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="synthetic-", dir=HERE) as directory:
        run(Path(directory))
    print("original retry summary process smoke passed")
