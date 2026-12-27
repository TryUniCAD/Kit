# SPDX-License-Identifier: MIT

import argparse
from decimal import InvalidOperation
import json
from pathlib import Path
import sys

from CheckOriginalQualifiedRead import check, decimal_number
from CompareOriginalRankings import compare_originals
from JoinFieldBatch import finite_number, hex_id, pinned_arguments, publish_report, read_inputs, read_pinned, require, text, unique_keys

SNAPSHOTS = ("join", "field_batch", "roster", "before", "after_roster", "after")
CHECK_INPUTS = {"field_batch": "field_batch", "roster": "roster", "ranking": "before", "join_report": "join"}


def exact_json(raw):
    return json.loads(raw, object_pairs_hook=unique_keys, parse_float=decimal_number, parse_constant=finite_number)


def check_receipts(specs, paths, pins, raw):
    shared = {label: exact_json(raw[key]) for label, key in CHECK_INPUTS.items()}
    shared_pins = {label: pins[key] for label, key in CHECK_INPUTS.items()}
    receipts = {}
    for source, slot, receipt_path, pin, validation, rule in specs:
        require(hex_id(source) and text(slot), "invalid expected receipt source or slot")
        require(source not in receipts, "more than one receipt supplied for a source")
        require(hex_id(validation) and hex_id(rule), "invalid independently recorded validation or rule pin")
        label = f"receipt:{source}"
        path = Path(receipt_path)
        raw[label] = read_pinned("receipt", path, pin)
        paths[label], pins[label] = path, pin
        receipt = exact_json(raw[label])
        require(isinstance(receipt, dict) and receipt.get("source") == source,
                "QualifiedRead source differs from the requested original")
        checked = check(dict(shared, receipt=receipt), dict(shared_pins, receipt=pin), validation, rule)
        matched = checked["original"]["field_batch"]
        require(matched["slot"] == slot, "QualifiedRead slot differs from the requested slot")
        receipts[source] = dict(slot=slot, receipt_sha256=pin, validation_sha256=validation,
                                rule_sha256=rule, receipt_comparison=checked["receipt_comparison"])
    return receipts


def report_summary(data, pins, receipts, rankings):
    comparison = rankings["comparison"]
    originals = {}
    cohort_regressions = {}
    for source, part in comparison["parts"].items():
        if source in receipts:
            originals[source] = dict(
                original=part["original"],
                split=part["split"],
                **receipts[source],
                ranking=dict(
                    before=data["before"]["parts"][source]["gaps"],
                    after=data["after"]["parts"][source]["gaps"],
                    closed=part["closed"],
                    moved=part["moved"],
                    added=part["added"],
                    refused=part["refused"],
                ),
            )
        if part["refused"]:
            cohort_regressions[source] = dict(
                original=part["original"],
                reason=part["refused"],
                receipt_compared=source in receipts,
                lost_feature_count=len(part["lost_features"]),
                decreased_coverage_kinds=part["decreased"],
                added_gaps=part["added"],
            )
    return dict(
        schema_version=1,
        scope="offline_original_retry_summary_only",
        status="pending",
        input_sha256=pins,
        intake_batch=rankings["intake_batch"],
        after_intake_batch=rankings["after_intake_batch"],
        reviewed_roster_sha256=rankings["reviewed_roster_sha256"],
        before_reader_revision=rankings["before_reader_revision"],
        after_reader_revision=rankings["after_reader_revision"],
        grouping_rule_sha256=rankings["grouping_rule_sha256"],
        field_batch_revision=data["field_batch"]["revision"],
        originals=originals,
        cohort_ranking_counts={key: comparison[key] for key in ("closed", "moved", "added", "refused")},
        cohort_regressions=cohort_regressions,
        cohort_added_gaps={source: row["added"] for source, row in comparison["parts"].items() if row["added"]},
        source_bytes="not_checked",
        source_freshness="not_checked",
        current_qualification="not_checked",
        retry_eligibility="not_checked",
        unseen_validation="not_established",
        native_acceptance="not_established",
        capture_authorized=False,
        portable_complete=False,
        repair_credit=False,
    )


def main():
    parser = argparse.ArgumentParser(
        description="Summarize pinned QualifiedRead receipts and ranking changes for original parts.",
        allow_abbrev=False,
    )
    pinned_arguments(parser, SNAPSHOTS)
    parser.add_argument(
        "--receipt", required=True, action="append", nargs=6,
        metavar=("SOURCE_SHA256", "SLOT", "PATH", "RECEIPT_SHA256", "VALIDATION_SHA256", "RULE_SHA256"),
        help="one independently pinned QualifiedRead receipt per original source; repeat for additional sources",
    )
    args = parser.parse_args()
    paths, pins, raw, data = read_inputs(args, SNAPSHOTS)
    snapshot_pins = pins.copy()
    receipts = check_receipts(args.receipt, paths, pins, raw)
    rankings = compare_originals(data, snapshot_pins)
    report = report_summary(data, snapshot_pins, receipts, rankings)
    publish_report(args.output, report, paths, pins, raw)
    return 3


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, InvalidOperation, RecursionError) as error:
        print(f"refused: {error}", file=sys.stderr)
        sys.exit(2)
    except (KeyError, TypeError):
        print("refused: invalid snapshot or receipt structure", file=sys.stderr)
        sys.exit(2)
