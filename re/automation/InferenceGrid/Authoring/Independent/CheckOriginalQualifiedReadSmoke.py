# SPDX-License-Identifier: MIT

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
VALIDATION = sha256(b"independent synthetic validation export").hexdigest()
SOURCE = sha256(b"synthetic source identity only").hexdigest()
OTHER = sha256(b"another synthetic source identity only").hexdigest()
INPUTS = {"field-batch": "FieldBatch.json", "roster": "Current.json", "ranking": "Ranking.json",
          "join-report": "JoinFieldBatch.json", "receipt": "QualifiedRead.json"}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def write_json(path, data):
    path.write_text(json.dumps(data, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def invoke(script, args):
    return subprocess.run([sys.executable, "-B", str(HERE / script), *args], cwd=HERE,
                          capture_output=True, text=True, timeout=15, check=False)


def fixture():
    revision, baseline, build, slot = "a" * 40, "b" * 64, "synthetic-build", "switch/synthetic"
    fields = {"mode": 1, "depth": 2.5, "details": [{"enabled": True, "name": "synthetic", "other": None}]}
    row = dict(slot=slot, source=SOURCE, checkpoint="c" * 64, native="d" * 64, fields=fields)
    batch = dict(revision=revision, baseline=baseline, build=build, coverage_sha256="e" * 64,
                 matched=[row], held=[], unqualified=[], native_acceptance="not_established", portable_complete=False)
    intake = "f" * 24
    gap = "1" * 16
    roster = dict(batch=intake, key=intake, held={}, files={"nested/Original.SLDPRT": SOURCE})
    part = dict(paths=[f"NeverOpen/{SOURCE}.SLDPRT"], split="discovery", gaps=[gap])
    ranking = dict(schema_version=1, scope="research_only", capture_authorized=False,
                   native_acceptance="not_established", reader_revision="2" * 40, rule_sha256="3" * 64,
                   parts={SOURCE: part}, unavailable={},
                   ranked=[dict(gap=gap, sources={SOURCE: 1}, usable_sources=[SOURCE])])
    receipt = dict(revision=revision, baseline=baseline, build=build, slot=slot, source=SOURCE, rule="4" * 64,
                   independent_cases=2, fields=deepcopy(fields), validation_sha256=VALIDATION,
                   scope="registered_fields_only", portable_complete=False, native_acceptance="not_established")
    return {"field-batch": batch, "roster": roster, "ranking": ranking, "receipt": receipt}


def pinned_args(files):
    args = []
    for label, path in files.items():
        args.extend([f"--{label}", str(path), f"--{label}-sha256", sha256(path.read_bytes()).hexdigest()])
    return args


def make_case(root, name, data, expected_join=0):
    directory = root / name
    directory.mkdir()
    files = {label: directory / path for label, path in INPUTS.items()}
    for label, value in data.items():
        write_json(files[label], value)
    join_files = {label: files[label] for label in ("field-batch", "roster", "ranking")}
    result = invoke("JoinFieldBatch.py", [*pinned_args(join_files), "--output", str(files["join-report"])])
    require(result.returncode == expected_join and files["join-report"].is_file(),
            f"{name}: join exit {result.returncode}: {result.stderr}")
    return files


def check_case(files, *, expected, diagnostic="", overrides=None, occupied=False,
               omit_validation=False, validation=VALIDATION):
    output = files["receipt"].parent / "Comparison.json"
    if occupied:
        output.write_bytes(b"existing private report\n")
    args = [*pinned_args(files), "--rule-sha256", "4" * 64, "--output", str(output)]
    if not omit_validation:
        args.extend(["--validation-sha256", validation])
    for key, value in (overrides or {}).items():
        args[args.index(key) + 1] = value
    result = invoke("CheckOriginalQualifiedRead.py", args)
    name = output.parent.name
    require(result.returncode == expected and diagnostic in result.stderr,
            f"{name}: comparison exit {result.returncode}: {result.stderr}")
    if expected == 2:
        if occupied:
            require(output.read_bytes() == b"existing private report\n", f"{name}: overwrote the report")
        else:
            require(not output.exists(), f"{name}: published a refused comparison")
        return
    report = json.loads(output.read_bytes())
    joined = json.loads(files["join-report"].read_bytes())
    require(report["scope"] == "offline_qualified_read_comparison_only"
            and report["status"] == "pending" and report["receipt_comparison"] == "exact_match",
            f"{name}: invalid comparison scope or status")
    require(report["original"] == next(row for row in joined["originals"] if row["source_sha256"] == SOURCE)
            and report["field_batch"] == joined["field_batch"] and report["reader_revision"] == joined["reader_revision"],
            f"{name}: did not preserve original or FieldBatch identity")
    expected_pins = {label.replace("-", "_"): sha256(path.read_bytes()).hexdigest() for label, path in files.items()}
    require(report["input_sha256"] == expected_pins and report["validation_sha256"] == VALIDATION and report["rule_sha256"] == "4" * 64,
            f"{name}: did not retain the evidence pins")
    for key in ("source_bytes", "source_freshness", "current_qualification", "retry_eligibility",
                "unseen_validation", "native_acceptance", "capture_authorized", "portable_complete", "repair_credit"):
        require(type(report[key]) is type(joined[key]) and report[key] == joined[key], f"{name}: promoted {key}")


def run(root):
    check_case(make_case(root, "match", fixture()), expected=3)

    data = fixture()
    data["receipt"]["selection"] = dict(shape="5" * 64, training={}, source=SOURCE, validation_sha256=VALIDATION)
    data["roster"]["files"]["Unresolved.SLDPRT"] = OTHER
    data["ranking"]["unavailable"][OTHER] = "synthetic ranking hold"
    check_case(make_case(root, "automatic-match-with-other-hold", data, 3), expected=3)

    mismatches = {
        "baseline": ("0" * 64, "baseline differs"),
        "build": ("other-build", "build differs"),
        "revision": ("2" * 40, "revision differs"),
        "slot": ("switch/other", "slot differs"),
        "rule": ("7" * 64, "rule pin mismatch"),
        "source": (OTHER, "absent or ambiguous"),
        "validation_sha256": ("0" * 64, "validation pin mismatch"),
        "independent_cases": (2.0, "independent case count"),
        "native_acceptance": ("established", "receipt scope"),
        "selection": ({"source": OTHER, "validation_sha256": VALIDATION}, "selection differs"),
    }
    for key, (value, diagnostic) in mismatches.items():
        data = fixture()
        data["receipt"][key] = value
        check_case(make_case(root, f"wrong-{key}", data), expected=2, diagnostic=diagnostic)

    for label, key, value in (
        ("changed-value", "depth", 2.75),
        ("integer-to-float", "mode", 1.0),
        ("integer-to-boolean", "mode", True),
        ("nested-boolean-to-integer", "details", [{"enabled": 1, "name": "synthetic", "other": None}]),
        ("added-field", "added", 0),
    ):
        data = fixture()
        data["receipt"]["fields"][key] = value
        check_case(make_case(root, label, data), expected=2, diagnostic="field names, values or types differ")

    data = fixture()
    del data["receipt"]["fields"]["depth"]
    check_case(make_case(root, "removed-field", data), expected=2, diagnostic="field names, values or types differ")

    for name, old, new, diagnostic in (
        ("duplicate-key", '"depth": 2.5', '"depth": 2.5, "depth": 2.5', "duplicate JSON key"),
        ("nonfinite", '"depth": 2.5', '"depth": NaN', "nonfinite JSON value"),
        ("rounded-value", '"depth": 2.5', '"depth": 2.5000000000000000001', "field names, values or types differ"),
    ):
        files = make_case(root, name, fixture())
        receipt = files["receipt"]
        payload = receipt.read_text(encoding="utf-8")
        require(old in payload, f"{name}: missing replacement")
        receipt.write_text(payload.replace(old, new), encoding="utf-8")
        check_case(files, expected=2, diagnostic=diagnostic)

    for split in ("holdout", "quarantine"):
        data = fixture()
        data["ranking"]["parts"][SOURCE]["split"] = split
        data["ranking"]["ranked"][0]["usable_sources"] = []
        check_case(make_case(root, split, data, 3), expected=2, diagnostic="reserved_split")

    for status in ("field_batch_held", "absent_from_field_batch", "ranking_unavailable"):
        data = fixture()
        if status in ("field_batch_held", "absent_from_field_batch"):
            matched = data["field-batch"]["matched"][0]
            matched["source"] = OTHER
            if status == "field_batch_held":
                data["field-batch"]["held"] = [dict(source=SOURCE, slot=matched["slot"], reason="synthetic hold")]
        else:
            del data["ranking"]["parts"][SOURCE]
            data["ranking"]["unavailable"][SOURCE] = "synthetic ranking hold"
            data["ranking"]["ranked"] = []
        check_case(make_case(root, status, data, 3), expected=2, diagnostic=status)

    for key, value in (("schema_version", True), ("retry_eligibility", "eligible"), ("originals", [])):
        files = make_case(root, f"altered-join-{key}", fixture())
        report = json.loads(files["join-report"].read_bytes())
        report[key] = value
        write_json(files["join-report"], report)
        check_case(files, expected=2, diagnostic="differs from the recomputed join")

    for label in INPUTS:
        files = make_case(root, f"wrong-{label}-pin", fixture())
        check_case(files, expected=2, diagnostic="pin mismatch", overrides={f"--{label}-sha256": "0" * 64})

    files = make_case(root, "invalid-external-validation-pin", fixture())
    check_case(files, expected=2, diagnostic="invalid independently recorded validation pin", validation="auto")
    files = make_case(root, "missing-external-validation-pin", fixture())
    check_case(files, expected=2, diagnostic="--validation-sha256", omit_validation=True)
    files = make_case(root, "occupied-output", fixture())
    check_case(files, expected=2, diagnostic="unused JSON output", occupied=True)

    files = make_case(root, "duplicate-field-batch-source", fixture())
    data = fixture()["field-batch"]
    data["matched"].append(deepcopy(data["matched"][0]))
    write_json(files["field-batch"], data)
    check_case(files, expected=2, diagnostic="ambiguous FieldBatch source identity")

    reports = list(root.glob("*/Comparison.json"))
    require(len(reports) == 3, "unexpected comparison publications")
    return len(list(root.iterdir())) - len(reports) + 1


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="kit-qualified-read-smoke-") as directory:
        refused = run(Path(directory))
    print(f"2 exact comparisons remained pending; {refused} refusals; existing output preserved")
