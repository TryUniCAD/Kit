# SPDX-License-Identifier: MIT
import sys

sys.dont_write_bytecode = True

from argparse import ArgumentParser
import os
from pathlib import Path
from sqlite3 import Error as SQLiteError
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

from SelectWriterPhase import ORDER, select
from PackEncoderRoundTrip import ORACLES
from PrepareWriterOwnerHandoff import compare_states, expected_profile, pinned_path, process_order
from PrepareWriterReopenInput import (
    EXPECTATION_LIMIT, NATIVE_LIMIT, RECORD_LIMIT, absolute, canonical_json, phase_inputs,
    read_artifact, read_pinned, read_record, require_sha256,
)
from ReconcileWriterCharges import reconcile
from VerifyWriterDecisionHistory import read_step, verify_history
from VerifyWriterDispatchJournal import replay_dispatch_journal
from VerifyWriterRebuilds import SEQUENCE_ANCHORS, retained_sequence


PACKING_LIMIT = len(ORDER) * RECORD_LIMIT + EXPECTATION_LIMIT
PENDING = {"status": "pending"}


def same(actual, expected, label):
    if canonical_json(actual) != canonical_json(expected):
        raise ValueError(f"{label} differs from replayed evidence")


def pinned_record(pin, filename, limit, label):
    path = pinned_path(pin, label)
    if path.name != filename:
        raise ValueError(f"{label} requires {filename}")
    raw, actual = read_pinned(path, pin["sha256"], limit, label)
    same(actual, pin, f"{label} pin")
    return path, read_record(raw)


def retained_builds(path, rebuild, handoff_pin, phase_pin, custody, workers, anchors):
    owner = custody["custody"]
    preparation = owner["preparation"]
    candidate = custody["candidate"]
    archive = Path(candidate["native_locator"]).name
    manifest = preparation["manifest"]
    builds = [
        {"directory": label, "candidate_sha256": candidate["sha256"],
         "candidate_bytes": candidate["bytes"], "manifest_sha256": manifest["sha256"]}
        for label in ("BuildA", "BuildB")
    ]
    same(rebuild, {
        "schema": "kit.sw2026.owner-measurement-rebuild-evidence.v1",
        "stage": "packing_prerequisite_only", "owner_handoff": handoff_pin, "phase_inputs": phase_pin,
        "request_sha256": owner["request_sha256"], "neutral_sha256": preparation["neutral"]["sha256"],
        "native_locator": candidate["native_locator"], "written_at": candidate["written_at"],
        "builds": builds, "worker_custody": workers, "write_verification": PENDING, **anchors,
    }, "rebuild report")
    for build in builds:
        folder = path.parent / build["directory"]
        for filename, pin, limit in ((archive, preparation["candidate"], NATIVE_LIMIT),
                                     ("Candidate.json", manifest, EXPECTATION_LIMIT)):
            current = {**pin, "path": str(folder / filename)}
            _, actual = read_pinned(folder / filename, pin["sha256"], limit, f"{build['directory']}/{filename}")
            same(actual, current, f"{build['directory']}/{filename} pin")
    return [build["directory"] for build in builds]


def check_history(handoff, packed, phase_pin, pins, workers, requests, predecessors, root_sha256, final_sha256):
    anchors, sequence = retained_sequence(handoff, predecessors)
    same({key: packed[key] for key in SEQUENCE_ANCHORS if key in packed}, anchors, "packing decision anchors")
    if (root_sha256 is None) != (final_sha256 is None):
        raise ValueError("supply both independently retained decision digests")
    if not anchors:
        if root_sha256 is not None:
            raise ValueError("decision digests supplied for a handoff without decision anchors")
        return [], [{"code": "decision_anchors_missing", "detail": (
            "Retain the root and final Decision.json pins and ordered predecessors in the packing inputs."
        )}]

    for key in SEQUENCE_ANCHORS:
        pinned_record(anchors[key], "Decision.json", EXPECTATION_LIMIT, key)
    holds = []
    if root_sha256 is not None:
        require_sha256(root_sha256, "independent root decision")
        require_sha256(final_sha256, "independent final decision")
        same((root_sha256, final_sha256), (sequence["sequence_root_sha256"], sequence["sequence_sha256"]),
             "independent decision digests")
    else:
        holds.append({"code": "independent_decision_digests_missing", "detail": (
            "Supply independently retained root and final decision SHA-256 digests."
        )})
    rows = [{"role": role, "request": requests["ControlAfter" if role == "FinalControl" else role],
             "record": pins[role], "custody": workers[role]} for role in ORDER]
    if not predecessors:
        root_previous, _, first = read_step(sequence["sequence_root"], sequence["sequence_root_sha256"],
                                            phase_pin, rows, requests)
        previous, _, last = read_step(sequence["sequence_path"], sequence["sequence_sha256"],
                                      phase_pin, rows, requests)
        if root_previous is not None or first["completed"]:
            raise ValueError("invalid root decision")
        if (last["status"] != "observations_complete_pending_owner_review"
                or type(previous) is not dict or set(previous) != {"path", "bytes", "sha256"}
                or type(previous["bytes"]) is not int or not 1 <= previous["bytes"] <= EXPECTATION_LIMIT
                or type(previous["path"]) is not str or not Path(previous["path"]).is_absolute()
                or Path(previous["path"]).name != "Decision.json" or ".." in Path(previous["path"]).parts):
            raise ValueError("invalid final decision")
        require_sha256(previous["sha256"], "final predecessor")
        holds.append({"code": "decision_predecessors_missing", "detail": (
            "Supply every intermediate Decision.json in chronological order, including reopen preparation."
        )})
        return [], holds

    paths = (sequence["sequence_root"], *predecessors, sequence["sequence_path"])
    verified = verify_history(
        paths, sequence["sequence_root_sha256"], sequence["sequence_sha256"],
        phase_pin, rows, requests, require_reopen_transition=True,
    )
    same(dict(zip(SEQUENCE_ANCHORS, verified, strict=True)), anchors, "replayed decision anchors")
    return verified, holds


def preflight(
    path, sha256, *, predecessors=(), root_sha256=None, final_sha256=None, journal=None, journal_sha256=None,
    ledger=None, ledger_sha256=None,
):
    if (ledger is None) != (ledger_sha256 is None):
        raise ValueError("supply both the owner ledger and its independently retained SHA-256 digest")
    if (journal is None) != (journal_sha256 is None):
        raise ValueError("supply both the dispatch journal and its independently retained SHA-256 digest")
    if journal is not None and (root_sha256 is None or final_sha256 is None):
        raise ValueError("dispatch journal requires both independently retained decision digests")
    if ledger is not None and journal is None:
        raise ValueError("owner ledger requires the independently pinned dispatch journal")
    if os.name != "nt":
        raise ValueError("packing preflight requires the original Windows evidence paths")
    if path.name != "PackingEvidence.json":
        raise ValueError("expected PackingEvidence.json")
    raw, packing_pin = read_pinned(path, sha256, PACKING_LIMIT, "packing evidence")
    packed = read_record(raw)
    if (packed.get("schema") != "kit.sw2026.owner-measurement-packing-evidence.v1"
            or packed.get("stage") != "packing_held" or packed.get("write_verification") != PENDING):
        raise ValueError("expected pending six-phase owner packing evidence")
    fields = {
        "schema", "stage", "owner_handoff", "rebuild_evidence", "candidate_sha256", "derivative",
        "phases", "phase_order", "numeric_checks", "holds", "write_verification",
    }
    if set(packed) - set(SEQUENCE_ANCHORS) != fields or type(packed["holds"]) is not list or not (
        packed["holds"] and all(type(hold) is str and hold for hold in packed["holds"])
    ):
        raise ValueError("invalid packing evidence fields or holds")
    same(packed["phase_order"], ORDER, "packing phase order")
    if type(packed["phases"]) is not dict or set(packed["phases"]) != set(ORDER):
        raise ValueError("packing evidence requires exactly six logical phases")

    _, handoff = pinned_record(packed["owner_handoff"], "OwnerHandoff.json", EXPECTATION_LIMIT, "owner handoff")
    rebuild_path, rebuild = pinned_record(
        packed["rebuild_evidence"], "RebuildEvidence.json", EXPECTATION_LIMIT, "rebuild evidence",
    )
    phase_path, _ = pinned_record(handoff["phase_inputs"], "PhaseInputs.json", EXPECTATION_LIMIT, "phase inputs")
    reopen_path, reopen = pinned_record(handoff["reopen_input"], "ReopenInput.json", EXPECTATION_LIMIT, "reopen input")
    custody, phase_pin, _ = phase_inputs(phase_path.parent, handoff["phase_inputs"]["sha256"])
    observations = handoff["observations"]
    if set(observations) != set(ORDER):
        raise ValueError("owner handoff requires exactly six observation pins")
    args = SimpleNamespace(
        phase_inputs=str(phase_path.parent), phase_sha256=phase_pin["sha256"],
        reopen_input=str(reopen_path.parent), reopen_sha256=handoff["reopen_input"]["sha256"],
        record=[(role, str(pinned_path(observations[role], role)), observations[role]["sha256"]) for role in ORDER],
    )
    _, selected_phase, pins, workers, requests = select(args, include_evidence=True)
    same(selected_phase, phase_pin, "selected phase inputs")
    records = {role: pinned_record(pins[role], "Record.json", RECORD_LIMIT, role)[1] for role in ORDER}
    expected = handoff["independent_expectations"]
    same(expected, {
        "path": custody["custody"]["expectations_path"], "sha256": custody["custody"]["expectations_sha256"],
    }, "independent expectations pin")
    derivative = reopen["derivative"]
    if derivative["sha256"] in {pin["sha256"] for pin in custody["controls"].values()}:
        raise ValueError("edited derivative matches an independent control's bytes")
    checks = compare_states(records, *expected_profile(custody, Path(expected["path"]), expected["sha256"]))
    decisions, holds = check_history(handoff, packed, phase_pin, pins, workers, requests,
                                     predecessors, root_sha256, final_sha256)
    anchors = {key: handoff[key] for key in SEQUENCE_ANCHORS if key in handoff}
    same(handoff, {
        "schema": "kit.sw2026.owner-measurement-comparison-handoff.v1",
        "stage": "owner_review_pending", "reopen_input": handoff["reopen_input"], "phase_inputs": phase_pin,
        "independent_expectations": expected, "observations": pins, "worker_custody": workers,
        "derivative": derivative, "distinct_owned_processes": len(records),
        "control_after_reopen": process_order(records), "numeric_checks": checks,
        "write_verification": PENDING, **anchors,
    }, "owner handoff")
    builds = retained_builds(rebuild_path, rebuild, packed["owner_handoff"], phase_pin, custody, workers, anchors)
    for role, record in records.items():
        same(packed["phases"][role], {
            "observation": pins[role], "observer_role": record["role"], "oracle_identity": record["oracle_identity"],
            "exit": record["exit"], "worker_custody": workers[role], "source_sha256": record["source_sha256"],
            "states": record["states"], "numeric_checks": checks[role],
        }, f"{role} packing row")
    count = sum(sum(states.values()) for states in checks.values())
    same(packed["numeric_checks"], count, "packing numeric check total")
    same(packed["candidate_sha256"], custody["candidate"]["sha256"], "packing candidate")
    same(packed["derivative"], derivative, "packing derivative")

    accounting_checks = {}
    if journal is None:
        journal_report = {"status": "not_supplied"}
        holds.append({"code": "dispatch_journal_missing", "detail": (
            "Supply the terminal dispatch journal and its independently retained SHA-256 digest for journal replay."
        )})
    else:
        if not decisions:
            raise ValueError("dispatch journal requires complete baseline decision history")
        journal_report, journal_phase, dispatches = replay_dispatch_journal(
            journal, journal_sha256, root_sha256=root_sha256, final_sha256=final_sha256,
        )
        same(
            (journal_report["root_decision"], journal_report["final_decision"]),
            decisions, "dispatch journal decision endpoints",
        )
        same(journal_phase, phase_pin, "dispatch journal phase inputs")
        if ledger is not None:
            terminal = journal_report["dispatch_journal"]
            output = Path(terminal["path"]).parent.parent
            charges = reconcile(
                output, ledger, phase_pin["sha256"], ledger_sha256, terminal["sha256"], phase_path,
            )
            same(
                (charges["phase_inputs_sha256"], charges["attempt_id"], charges["dispatches"],
                 charges["terminal_sha256"]),
                (phase_pin["sha256"], journal_report["attempt_id"], dispatches, terminal["sha256"]),
                "owner charge reconciliation bindings",
            )
            accounting_checks["charge_reconciliation"] = charges

    identity = records["ControlBefore"]["oracle_identity"]
    product = ORACLES.get((identity["build"], identity["sha256"]))
    if product is None:
        holds.append({"code": "known_oracle_identity_missing", "detail": (
            "Supply a qualified SOLIDWORKS build and executable digest for the six captured roles."
        )})
    holds.extend([
        {"code": "independent_native_capture_missing", "detail": (
            "Bind each role's pinned request, record, log and custody to independent native capture and fresh "
            "dispatch intervals. Verify the qualified product and revision and the encoded locator's absence "
            "around capture."
        )},
        {"code": "six_phase_attestation_route_missing", "detail": (
            "Define an explicitly selected six-phase result and custody route, including FinalControl, "
            "that the intended consumer can verify. The legacy packer requires five phases."
        )},
        {"code": "owner_attestation_review_pending", "detail": (
            "Have the owner review the independently verified result and custody bytes, healthy control "
            "bracket, driving edit, saved derivative and fresh reopen before any attestation."
        )},
    ])
    return {
        "schema": "kit.sw2026.six-phase-measurement-preflight.v1", "stage": "packing_held",
        "packing_evidence": packing_pin, "write_verification": PENDING, "capture_authorized": False,
        "offline_checks": {
            "phase_order": ORDER, "numeric_checks": checks, "total_numeric_checks": count,
            "retained_builds": builds, "decision_anchors_replayed": bool(decisions),
            "independent_decision_digests_matched": bool(decisions) and root_sha256 is not None,
            "known_oracle_product": product,
            "dispatch_journal": journal_report,
            **accounting_checks,
        },
        "packing_holds": packed["holds"],
        "outstanding": holds,
    }


def main(argv=None):
    parser = ArgumentParser(description="Diagnose prerequisites for retained six-phase writer evidence offline")
    parser.add_argument("--packing", required=True, type=Path)
    parser.add_argument("--packing-sha256", required=True)
    parser.add_argument("--journal", type=Path, help="path to DispatchJournal/SequenceCompleted.json")
    parser.add_argument("--journal-sha256", help="independently retained terminal journal digest")
    parser.add_argument("--ledger", type=Path, help="frozen owner SQLite ledger outside the sequence output")
    parser.add_argument("--ledger-sha256", help="independently retained owner ledger digest")
    parser.add_argument("--sequence-root-sha256", help="independently retained root decision hash")
    parser.add_argument("--sequence-sha256", help="independently retained final decision hash")
    parser.add_argument("--sequence-predecessor", type=Path, action="append", default=[],
                        help="intermediate Decision.json file, in order from root to final")
    args = parser.parse_args(argv)
    try:
        report = preflight(
            absolute(args.packing), args.packing_sha256,
            predecessors=tuple(absolute(path) for path in args.sequence_predecessor),
            root_sha256=args.sequence_root_sha256, final_sha256=args.sequence_sha256,
            journal=absolute(args.journal) if args.journal is not None else None,
            journal_sha256=args.journal_sha256,
            ledger=absolute(args.ledger) if args.ledger is not None else None,
            ledger_sha256=args.ledger_sha256,
        )
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RuntimeError, AttributeError, SQLiteError) as error:
        parser.exit(1, f"{parser.prog}: held: {error}\n")
    print(canonical_json(report).decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
