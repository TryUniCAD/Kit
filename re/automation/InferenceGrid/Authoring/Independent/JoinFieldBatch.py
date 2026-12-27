# SPDX-License-Identifier: MIT

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import tempfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def hex_id(value, width=64):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{width}}}", value) is not None


def unique_keys(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def finite_number(token):
    value = float(token)
    require(math.isfinite(value), "nonfinite JSON value")
    return value


def read_pinned(label, path, expected):
    require(path.suffix.lower() == ".json" and hex_id(expected), f"invalid {label} JSON path or pin")
    info = path.lstat()
    reparse = getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    require(stat.S_ISREG(info.st_mode) and not reparse, f"{label} must be a regular JSON file")
    limit = 16 * 1024 * 1024
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, f"{label} exceeds 16 MiB")
    require(hashlib.sha256(raw).hexdigest() == expected, f"{label} pin mismatch")
    return raw


def batch_rows(batch):
    require(isinstance(batch, dict), "FieldBatch must be a JSON object")
    require(batch.get("portable_complete") is False and batch.get("native_acceptance") == "not_established",
            "unexpected FieldBatch scope")
    require(hex_id(batch.get("revision"), 40) and hex_id(batch.get("baseline"))
            and hex_id(batch.get("coverage_sha256")) and text(batch.get("build")),
            "missing or invalid FieldBatch revision, baseline, coverage or build")
    unqualified = batch.get("unqualified")
    require(isinstance(unqualified, list) and all(text(slot) for slot in unqualified)
            and len(unqualified) == len(set(unqualified)), "invalid unqualified slot identities")
    excluded = set(unqualified)
    result = {}
    for status in ("matched", "held"):
        rows = batch.get(status)
        require(isinstance(rows, list), f"missing FieldBatch {status} rows")
        for row in rows:
            require(isinstance(row, dict) and hex_id(row.get("source")) and text(row.get("slot")),
                    f"missing or invalid FieldBatch {status} source or slot identity")
            source, slot = row["source"], row["slot"]
            require(source not in result, "ambiguous FieldBatch source identity")
            require(slot not in excluded, "FieldBatch row uses an unqualified slot")
            if status == "matched":
                fields = row.get("fields")
                require(hex_id(row.get("checkpoint")) and hex_id(row.get("native"))
                        and isinstance(fields, dict) and fields and all(text(name) for name in fields),
                        "missing or invalid FieldBatch checkpoint, native digest or field identity")
                result[source] = dict(status=status, slot=slot, checkpoint=row["checkpoint"],
                                      native=row["native"], field_names=sorted(fields))
            else:
                require(isinstance(row.get("reason"), str), "missing FieldBatch hold reason")
                result[source] = dict(status=status, slot=slot, reason=row["reason"])
    require(bool(result), "empty FieldBatch source roster")
    matched = {row["slot"] for row in batch["matched"]}
    require(all(row["slot"] in matched for row in batch["held"]), "held slot without a matched anchor")
    return result


def original_rows(roster, ranking):
    require(isinstance(roster, dict) and isinstance(ranking, dict), "intake and ranking must be JSON objects")
    require(hex_id(roster.get("batch"), 24) and roster.get("batch") == roster.get("key"),
            "missing or inconsistent intake batch identity")
    require(isinstance(roster.get("held"), dict) and not roster["held"],
            "intake contains original paths without source hashes")
    require(type(ranking.get("schema_version")) is int and ranking["schema_version"] == 1
            and ranking.get("scope") == "research_only" and ranking.get("capture_authorized") is False
            and ranking.get("native_acceptance") == "not_established"
            and hex_id(ranking.get("reader_revision"), 40) and hex_id(ranking.get("rule_sha256")),
            "invalid ranking schema, scope or reader identity")
    reviewed_key = "reviewed_roster_sha256"
    if reviewed_key in roster or reviewed_key in ranking:
        require(hex_id(roster.get(reviewed_key)) and ranking.get(reviewed_key) == roster[reviewed_key],
                "stale or missing reviewed roster pin")

    files, parts, unavailable = roster.get("files"), ranking.get("parts"), ranking.get("unavailable")
    require(isinstance(files, dict) and bool(files) and isinstance(parts, dict) and isinstance(unavailable, dict),
            "missing original or ranked source roster")
    originals = {}
    names = set()
    for name, source in files.items():
        require(text(name) and name.lower().endswith(".sldprt")
                and not any(mark in name for mark in ("\\", ":", "\x00"))
                and all(part not in ("", ".", "..") and not part.endswith((" ", "."))
                        for part in name.split("/")) and hex_id(source),
                "missing or invalid original path or source identity")
        require(source not in originals and name.casefold() not in names, "ambiguous original source identity")
        originals[source] = name
        names.add(name.casefold())
    ranked_sources = parts.keys() | unavailable.keys()
    require(not (parts.keys() & unavailable.keys()) and ranked_sources == originals.keys(),
            "stale or incomplete ranked source roster")
    for source, part in parts.items():
        require(isinstance(part, dict) and isinstance(part.get("paths"), list) and len(part["paths"]) == 1
                and text(part["paths"][0]), "missing or ambiguous ranked path identity")
        staged_name = part["paths"][0].replace("\\", "/").rsplit("/", 1)[-1]
        require(staged_name.lower() == source + ".sldprt", "stale ranked path metadata")
        require(part.get("split") in ("discovery", "unregistered", "holdout", "quarantine"),
                "unknown ranked split metadata")
    require(all(isinstance(reason, str) and reason for reason in unavailable.values()), "missing unavailable source reason")
    ranked = ranking.get("ranked")
    require(isinstance(ranked, list), "missing ranked gap inventory")
    by_source = {source: set() for source in parts}
    seen = set()
    for gap in ranked:
        require(isinstance(gap, dict) and hex_id(gap.get("gap"), 16) and gap["gap"] not in seen,
                "invalid or repeated ranked gap")
        seen.add(gap["gap"])
        sources = gap.get("sources")
        require(isinstance(sources, dict) and sources and sources.keys() <= parts.keys(),
                "invalid ranked gap sources")
        usable = sorted(source for source in sources if parts[source]["split"] in ("discovery", "unregistered"))
        require(gap.get("usable_sources") == usable, "ranked usable sources differ from source splits")
        for source in sources:
            by_source[source].add(gap["gap"])
    for source, part in parts.items():
        require(part.get("gaps") == sorted(by_source[source]), "ranked gap inventory differs from part")
    return originals, parts, unavailable


def join(batch, roster, ranking, pins):
    replay = batch_rows(batch)
    originals, parts, unavailable = original_rows(roster, ranking)
    items = []
    for source, name in sorted(originals.items(), key=lambda item: item[1]):
        item = dict(original=name, source_sha256=source)
        if source in unavailable:
            item.update(status="ranking_unavailable", reason=unavailable[source])
        elif parts[source]["split"] in ("holdout", "quarantine"):
            item.update(status="reserved_split", split=parts[source]["split"])
        elif source not in replay:
            item.update(status="absent_from_field_batch", split=parts[source]["split"])
        else:
            row = replay[source]
            item.update(status="source_identity_match" if row["status"] == "matched" else "field_batch_held",
                        split=parts[source]["split"], field_batch=row)
        items.append(item)
    gaps = {source: part["gaps"] for source, part in parts.items()
            if part["split"] in ("discovery", "unregistered")}
    return dict(gaps_by_source=gaps, repair_credit=False, schema_version=1, scope="offline_source_identity_join_only", input_sha256=pins,
                intake_batch=roster["batch"], reader_revision=ranking["reader_revision"],
                field_batch={key: batch[key] for key in ("revision", "baseline", "coverage_sha256", "build", "unqualified")},
                originals=items,
                field_batch_without_original=[
                    dict(source_sha256=source, slot=replay[source]["slot"], status=replay[source]["status"])
                    for source in sorted(replay.keys() - originals.keys())
                ],
                source_bytes="not_checked", source_freshness="not_checked", capture_authorized=False,
                current_qualification="not_checked", retry_eligibility="not_checked", unseen_validation="not_established",
                native_acceptance="not_established", portable_complete=False)


def pinned_arguments(parser, labels):
    for label in labels:
        option = "--" + label.replace("_", "-")
        parser.add_argument(option, required=True, type=Path)
        parser.add_argument(option + "-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)


def read_inputs(args, labels):
    require(args.output.suffix.lower() == ".json" and not os.path.lexists(args.output),
            "use an unused JSON output path")

    paths = {label: getattr(args, label) for label in labels}
    pins = {label: getattr(args, label + "_sha256") for label in labels}
    raw = {label: read_pinned(label, paths[label], pins[label]) for label in labels}
    data = {label: json.loads(raw[label], object_pairs_hook=unique_keys, parse_float=finite_number,
                             parse_constant=finite_number) for label in labels}
    return paths, pins, raw, data


def publish_report(output, report, paths, pins, raw):
    with tempfile.TemporaryDirectory(prefix=".field-report-", dir=output.parent) as temp:
        staged = Path(temp) / "report.json"
        with staged.open("x", encoding="utf-8") as file:
            json.dump(report, file, indent=2, sort_keys=True, allow_nan=False)
            file.write("\n")
        for label in paths:
            require(read_pinned(label, paths[label], pins[label]) == raw[label], f"{label} changed during report")
        os.link(staged, output)


def main():
    parser = argparse.ArgumentParser(description="Join pinned intake and FieldBatch metadata by exact source SHA-256.",
                                     allow_abbrev=False)
    labels = ("field_batch", "roster", "ranking")
    pinned_arguments(parser, labels)
    args = parser.parse_args()
    paths, pins, raw, data = read_inputs(args, labels)
    report = join(data["field_batch"], data["roster"], data["ranking"], pins)
    publish_report(args.output, report, paths, pins, raw)

    return 3 if data["field_batch"]["held"] or report["field_batch"]["unqualified"] or any(
        row["status"] != "source_identity_match" for row in report["originals"]
    ) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RecursionError) as error:
        print(f"refused: {error}", file=sys.stderr)
        sys.exit(2)
