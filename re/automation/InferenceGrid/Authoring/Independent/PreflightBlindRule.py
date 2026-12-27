# SPDX-License-Identifier: MIT
"""Check that an owner-pinned blind evaluation agrees with an independent verifier report."""

import argparse
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tarfile

from RuleContract import DIRECTION_RULE, HEX, evaluation, load, pinned_bytes, require
from SubmitBlindRule import ROOT, blind_record

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

from CaseEvidence import CompareNative, Observe
from VerifierObservations import VerifiedObservations
from Records import digest
from BlindAdmission import DIRECTION_ATTESTATION, report_reservation, verify_direction
from VerifyRules import OBSERVATION_VERSION


def exact(left, right):
    return type(left) is type(right) and left == right


def observations(proof, units):
    cases = proof["evidence"]
    require(len(cases) >= 2 and len({case["case"] for case in cases}) == len(cases),
            "at least two distinct verifier cases are required")
    require(len({tuple(case["source"]) for case in cases}) == len(cases), "duplicate verifier source receipts")
    rows, sources, files, checkpoints = {}, set(), {}, set()
    for case in cases:
        samples = case["files"]
        require(len(samples) >= 3, "missing baseline and edited saves")
        checkpoint, = {sample["checkpoint"] for sample in samples}
        require(HEX.fullmatch(checkpoint) and checkpoint not in checkpoints, "invalid or repeated checkpoint")
        checkpoints.add(checkpoint)
        first = samples[0]
        pin = first["measurement"]
        path = Path(pin["path"])
        require(path.is_absolute() and HEX.fullmatch(pin["sha256"]), "missing exact measurement pin")
        require(all(sample["measurement"] == pin and sample["bundle"]["sha256"] == first["bundle"]["sha256"]
                    for sample in samples), "mixed measurement or bundle within verifier case")
        key = (path, pin["sha256"])
        if key not in files:
            files[key] = load(pinned_bytes(path, pin["sha256"], ROOT))
        capture = files[key]
        names = {sample["bundle"]["member"] for sample in samples}
        require(len(names) == len(samples), "repeated verifier save")
        reopened = VerifiedObservations(capture, names)["reopened_files"]
        saves = {save["file"]: save for save in capture["saves"]}
        measured = {field: set() for field in units}
        for sample in samples:
            source = sample["source"]
            require(HEX.fullmatch(source) and source not in sources, "invalid or repeated verifier source")
            sources.add(source)
            bundle = sample["bundle"]
            name = bundle["member"]
            require(HEX.fullmatch(bundle["sha256"]) and Path(name).name == name,
                    "missing exact bundle member pin")
            saved = saves[name]
            require(saved["sha256"] == source and not saved["save_errors"],
                    "measurement file does not identify the exact saved source")
            require(sample["build"] == capture["exact_application_build"], "measurement build differs")
            native = reopened[name]
            Observe(None, native)
            require(digest(native) == sample["native"], "reopened observation digest differs")
            fields = sample["fields"]
            observed = CompareNative(proof["worker"], fields, native, observations=True)
            require(set(fields) == units.keys() == sample["measured"].keys()
                    and all(exact(value, sample["measured"][field]) for field, value in observed.items()),
                    "independent measured fields differ")
            for field, projection in fields.items():
                if type(projection) is bool:
                    require(units[field] == "1", "switch unit differs")
                    predicted = projection
                else:
                    require(units[field] == projection["unit"], "projection unit differs")
                    predicted = projection["value"]
                rows[source, field] = (pin["sha256"], predicted, observed[field])
                measured[field].add(observed[field])
        require(all(len(values) >= 2 for values in measured.values()), "native observations lack independent field edits")
    return rows


def preflight(args, *, reader=None):
    with report_reservation(args) as report:
        return check_candidate(args, report, reader=reader)


def check_candidate(args, report, *, reader=None):
    directory = args.evaluations.resolve(strict=True)
    rule = blind_record(args.record, args.record_sha256, directory)
    if reader is not None:
        require(rule["reader_revision"] == reader["revision"]
                and Path(rule["reader_root"]).resolve(strict=True) == Path(reader["root"]).resolve(strict=True),
                "blind candidate targets another intake reader")
    if report.get("kind") == DIRECTION_ATTESTATION:
        return verify_direction(args, rule, report)
    require(rule["rule_id"] != DIRECTION_RULE, "blind direction validation requires owner settlement")
    require(report.get("observation_version") == OBSERVATION_VERSION, "verifier report lacks row-level observation pins")
    require(report["native_acceptance"] == "not_established" and report["reader_revision"] == rule["reader_revision"],
            "verifier report names another reader or acceptance scope")
    require(HEX.fullmatch(report["baseline"]) and HEX.fullmatch(report["snapshot_sha256"]), "missing verifier input pins")
    proof = report["qualified"][args.slot]
    for item in (report, proof):
        require(item.get("validation_evidence", "blind") == "blind", "verifier evidence was disclosed")
    require(HEX.fullmatch(proof["rule"]), "missing frozen rule identity")
    binding = dict(report_sha256=args.report_sha256, slot=args.slot, rule=proof["rule"])
    units = {field["name"]: field["unit"] for field in rule["fields"]}
    require(len(units) == len(rule["fields"]), "duplicate candidate field")
    rows = observations(proof, units)
    count = len(rows)
    seen_sources = set()
    pinned_sources = set()
    for ref in rule["evaluations"]:
        if ref["role"] != "validation":
            continue
        path = (ROOT / ref["path"]).resolve(strict=True)
        require(path.parent == directory, "validation evaluation is outside the supplied directory")
        ev = evaluation(load(pinned_bytes(path, ref["sha256"], ROOT)))
        require(ev.get("verifier") == binding, "owner evaluation lacks the exact verifier binding")
        roster = set(ev["roster"])
        require(len(roster) == len(ev["roster"]) and roster.isdisjoint(seen_sources)
                and roster == {row["source_sha256"] for row in ev["rows"]},
                "incomplete or overlapping validation roster")
        seen_sources.update(roster)
        for row in ev["rows"]:
            source, field = row["source_sha256"], row["field"]
            key = (source, field)
            require(key in rows, "unexpected or repeated validation row")
            measurement, predicted, observed = rows.pop(key)
            require(row["matched"] is True and exact(row["predicted"], predicted)
                    and exact(row["measured"], observed) and row["measurement_sha256"] == measurement,
                    "owner row differs from the independent verifier observation")
            for name, identity in ((row["source_path"], source), (row["measurement_path"], measurement)):
                pin = (name, identity)
                if pin not in pinned_sources:
                    pinned_bytes(name, identity, ROOT)
                    pinned_sources.add(pin)
    require(not rows, "owner evaluation dropped verifier rows")
    return dict(status="ready_for_submission", knowledge_sha256=args.record_sha256,
                verifier=binding, rows=count, native_acceptance="not_established")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("record", "evaluations", "report", "exposure-store"):
        parser.add_argument("--" + name, required=True, type=Path)
    for name in ("record-sha256", "report-sha256", "slot"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    try:
        result = preflight(args)
        print(json.dumps(result, sort_keys=True))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error,
            subprocess.SubprocessError, tarfile.TarError, OverflowError, RecursionError) as error:
        print(json.dumps(dict(status="held", reasons=[str(error) or type(error).__name__])))
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
