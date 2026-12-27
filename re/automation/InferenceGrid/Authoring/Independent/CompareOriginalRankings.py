# SPDX-License-Identifier: MIT

import argparse
import json
import sys

from GapRanking import CATEGORIES, Compare
from JoinFieldBatch import join, original_rows, pinned_arguments, publish_report, read_inputs, require, text

RESERVED_SPLITS = ("holdout", "quarantine")
JOIN_INPUTS = {"field_batch": "field_batch", "roster": "roster", "ranking": "before"}
REVIEWED_ROSTER = "reviewed_roster_sha256"


def comparison_ranking(ranking, parts, entries):
    for source, part in parts.items():
        require(part["split"] not in RESERVED_SPLITS, "reserved ranking split")
        require(part["split"] == entries[source]["split"], "ranking split differs from JoinFieldBatch")
        roster, coverage = part.get("roster"), part.get("coverage")
        require(type(part.get("strict")) is bool and isinstance(roster, list) and isinstance(coverage, dict)
                and all(type(count) is int and count >= 0 for count in coverage.values()),
                "invalid ranking comparison inputs")
        require(all(isinstance(row, list) and len(row) == 2 and text(row[0])
                    and (row[1] is None or isinstance(row[1], str)) for row in roster)
                and len({row[0] for row in roster}) == len(roster), "invalid ranking feature roster")

    descriptions = {}
    for gap in ranking["ranked"]:
        require(text(gap.get("stage")) and isinstance(gap.get("reason"), str)
                and gap.get("category") in CATEGORIES
                and "owner" in gap and (gap["owner"] is None or isinstance(gap["owner"], dict))
                and ("field" not in gap or text(gap["field"])), "invalid ranked gap description")
        for record in gap["sources"].values():
            require(isinstance(record, dict)
                    and isinstance(record.get("features"), list) and all(text(feature) for feature in record["features"])
                    and isinstance(record.get("evidence"), list)
                    and all(isinstance(item, str) for item in record["evidence"]), "invalid ranked per-source evidence")
        descriptions[gap["gap"]] = {key: gap[key] for key in ("stage", "reason", "category", "owner", "field")
                                    if key in gap}
    return descriptions


def compare_originals(data, pins):
    before, after = data["before"], data["after"]
    join_pins = {label: pins[key] for label, key in JOIN_INPUTS.items()}
    joined = join(data["field_batch"], data["roster"], before, join_pins)
    require(json.dumps(data["join"], sort_keys=True) == json.dumps(joined, sort_keys=True),
            "JoinFieldBatch report differs from pinned producer inputs")
    require(all(row["status"] != "reserved_split" for row in joined["originals"]), "reserved JoinFieldBatch split")
    require(not before["unavailable"], "comparison requires complete evidence on both sides")
    entries = {row["source_sha256"]: row for row in joined["originals"]}
    originals, parts, unavailable = original_rows(data["after_roster"], after)
    require(originals == {source: row["original"] for source, row in entries.items()},
            "original filenames or source identities differ between intake rosters")
    require(not unavailable, "comparison requires complete evidence on both sides")

    old_gaps = comparison_ranking(before, before["parts"], entries)
    new_gaps = comparison_ranking(after, parts, entries)
    require(all(old_gaps[gap] == new_gaps[gap] for gap in old_gaps.keys() & new_gaps.keys()),
            "shared gap descriptions differ between rankings")
    before_pin, after_pin = before.get(REVIEWED_ROSTER), after.get(REVIEWED_ROSTER)
    after_batch = data["after_roster"]["batch"]
    roster_changed = before_pin != after_pin
    require(not roster_changed or joined["intake_batch"] != after_batch, "reviewed roster changed without a new intake batch")

    comparison = Compare(before, after)
    for source, part in comparison["parts"].items():
        part.pop("paths")
        part.update(original=originals[source], split=entries[source]["split"], field_join_status=entries[source]["status"])
    return dict(schema_version=1, scope="offline_original_ranking_comparison_only", input_sha256=pins,
                intake_batch=joined["intake_batch"], after_intake_batch=after_batch,
                reviewed_roster_sha256=dict(before=before_pin, after=after_pin, changed=roster_changed),
                before_reader_revision=before["reader_revision"], after_reader_revision=after["reader_revision"],
                grouping_rule_sha256=before["rule_sha256"], comparison=comparison,
                source_bytes="not_checked", source_freshness="not_checked", capture_authorized=False,
                retry_eligibility="not_checked", repair_credit=False, unseen_validation="not_established",
                native_acceptance="not_established", portable_complete=False)


def main():
    parser = argparse.ArgumentParser(description="Compare pinned before and after rankings for the joined originals.",
                                     allow_abbrev=False)
    labels = ("join", "field_batch", "roster", "before", "after_roster", "after")
    pinned_arguments(parser, labels)
    args = parser.parse_args()
    paths, pins, raw, data = read_inputs(args, labels)
    report = compare_originals(data, pins)
    publish_report(args.output, report, paths, pins, raw)
    return 3 if report["comparison"]["refused"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RecursionError) as error:
        print(f"refused: {error}", file=sys.stderr)
        sys.exit(2)
