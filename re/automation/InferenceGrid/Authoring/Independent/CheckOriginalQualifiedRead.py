# SPDX-License-Identifier: MIT

import argparse
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import sys
import tempfile

from JoinFieldBatch import finite_number, hex_id, join, read_pinned, require, text, unique_keys


LABELS = ("field_batch", "roster", "ranking", "join_report", "receipt")


def decimal_number(token):
    finite_number(token)
    return Decimal(token)


def exact(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(exact(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(exact(a, b) for a, b in zip(left, right))
    if isinstance(left, Decimal):
        return left == right and (not left.is_zero() or left.is_signed() == right.is_signed())
    return left == right


def check_receipt(receipt, batch, validation):
    required = {
        "revision", "source", "build", "slot", "rule", "fields", "baseline",
        "validation_sha256", "independent_cases", "scope", "portable_complete", "native_acceptance",
    }
    require(isinstance(receipt, dict) and required <= receipt.keys() <= required | {"selection"},
            "unsupported QualifiedRead receipt keys")
    require(receipt["scope"] == "registered_fields_only" and receipt["portable_complete"] is False
            and receipt["native_acceptance"] == "not_established", "unsupported QualifiedRead receipt scope")
    require(hex_id(receipt["source"]) and hex_id(receipt["rule"]) and text(receipt["slot"])
            and type(receipt["independent_cases"]) is int and receipt["independent_cases"] >= 2,
            "invalid QualifiedRead source, rule, slot or independent case count")
    require(receipt["validation_sha256"] == validation, "QualifiedRead validation pin mismatch")
    for key in ("baseline", "build", "revision"):
        require(exact(receipt[key], batch[key]), f"QualifiedRead {key} differs from FieldBatch")
    if "selection" in receipt:
        selection = receipt["selection"]
        require(isinstance(selection, dict) and selection.get("source") == receipt["source"]
                and selection.get("validation_sha256") == validation, "QualifiedRead selection differs from receipt")


def check(data, pins, validation, rule):
    batch, receipt = data["field_batch"], data["receipt"]
    recomputed = join(batch, data["roster"], data["ranking"], {label: pins[label] for label in LABELS[:3]})
    require(exact(data["join_report"], recomputed), "JoinFieldBatch report differs from the recomputed join")
    check_receipt(receipt, batch, validation)

    require(hex_id(rule) and receipt["rule"] == rule, "QualifiedRead rule pin mismatch")
    source = receipt["source"]
    originals = [row for row in recomputed["originals"] if row["source_sha256"] == source]
    require(len(originals) == 1, "QualifiedRead source is absent or ambiguous in the original intake")
    original = originals[0]
    require(original["status"] == "source_identity_match" and original.get("split") in ("discovery", "unregistered"),
            f"QualifiedRead source has join status {original['status']}; it needs a nonreserved matched original")

    matches = [row for row in batch["matched"] if row["source"] == source]
    require(len(matches) == 1, "QualifiedRead source needs exactly one matched FieldBatch row")
    matched = matches[0]
    require(exact(receipt["slot"], matched["slot"]), "QualifiedRead slot differs from FieldBatch")
    require(exact(receipt["fields"], matched["fields"]), "QualifiedRead field names, values or types differ from FieldBatch")

    return dict(
        schema_version=1, scope="offline_qualified_read_comparison_only", status="pending",
        receipt_comparison="exact_match", input_sha256=pins, validation_sha256=validation, rule_sha256=rule,
        intake_batch=recomputed["intake_batch"], reader_revision=recomputed["reader_revision"],
        field_batch=recomputed["field_batch"], original=original,
        source_bytes=recomputed["source_bytes"], source_freshness=recomputed["source_freshness"],
        current_qualification=recomputed["current_qualification"], retry_eligibility=recomputed["retry_eligibility"],
        unseen_validation=recomputed["unseen_validation"], native_acceptance=recomputed["native_acceptance"],
        capture_authorized=False, portable_complete=False, repair_credit=False,
    )


def main():
    parser = argparse.ArgumentParser(
        description="Compare a pinned QualifiedRead receipt with original part metadata offline.", allow_abbrev=False,
    )
    for label in LABELS:
        option = "--" + label.replace("_", "-")
        parser.add_argument(option, required=True, type=Path)
        parser.add_argument(option + "-sha256", required=True)
    parser.add_argument("--validation-sha256", required=True, help="independently recorded validation SHA-256")
    parser.add_argument("--rule-sha256", required=True, help="independently recorded frozen rule SHA-256")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    require(hex_id(args.validation_sha256), "invalid independently recorded validation pin")
    require(args.output.suffix.lower() == ".json" and not os.path.lexists(args.output), "use an unused JSON output path")

    paths = {label: getattr(args, label) for label in LABELS}
    pins = {label: getattr(args, label + "_sha256") for label in LABELS}
    raw = {label: read_pinned(label, paths[label], pins[label]) for label in LABELS}
    data = {
        label: json.loads(content, object_pairs_hook=unique_keys, parse_float=decimal_number, parse_constant=finite_number)
        for label, content in raw.items()
    }
    report = check(data, pins, args.validation_sha256, args.rule_sha256)
    with tempfile.TemporaryDirectory(prefix=".qualified-read-check-", dir=args.output.parent) as temp:
        staged = Path(temp) / "report.json"
        with staged.open("x", encoding="utf-8") as file:
            json.dump(report, file, indent=2, sort_keys=True, allow_nan=False)
            file.write("\n")
        for label in LABELS:
            require(read_pinned(label, paths[label], pins[label]) == raw[label], f"{label} changed during comparison")
        os.link(staged, args.output)

    return 3


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, InvalidOperation, RecursionError) as error:
        print(f"refused: {error}", file=sys.stderr)
        sys.exit(2)
