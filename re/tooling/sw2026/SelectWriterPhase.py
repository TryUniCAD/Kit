# SPDX-License-Identifier: MIT
"""Check the supplied writer history offline and identify the next required observation."""

import argparse
import json
from pathlib import Path
import sys

from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT / "src")]
from PrepareWriterPhaseInputs import prepare_phases
from PrepareWriterReopenInput import (
    phase_inputs,
    observation,
    reopen_evidence,
    read_pinned,
    read_record,
    read_artifact,
    canonical_json,
    EXPECTATION_LIMIT,
    exclusive_rename,
    sync_directory,
    write_artifact,
    require_sha256,
)
from VerifyWriterWorkerCustody import verify_workers

ORDER = (
    "ControlBefore",
    "EditControl",
    "CandidateGenerated",
    "ControlAfter",
    "CandidateReopen",
    "FinalControl",
)


def select(args, include_evidence=False):
    folder = Path(args.phase_inputs).resolve()
    custody, phase_pin, requests = phase_inputs(folder, args.phase_sha256)
    owner = custody["custody"]
    candidate = requests["CandidateGenerated"]
    with TemporaryDirectory(prefix="WriterSequence-") as tmp:
        regenerated = prepare_phases(
            owner["bundle"],
            owner["request_sha256"],
            owner["expectations_path"],
            owner["expectations_sha256"],
            candidate["executable"],
            candidate["executable_sha256"],
            Path(tmp) / "Phases",
        )
        if regenerated["sha256"] != args.phase_sha256:
            raise ValueError("phase custody differs from regenerated requests")
    if (args.reopen_input is None) != (args.reopen_sha256 is None):
        raise ValueError("reopen inputs must be supplied together")
    entries = args.record or []
    if len(entries) > len(ORDER) or [item[0] for item in entries] != list(ORDER[: len(entries)]):
        raise ValueError("records must be a contiguous prefix of the six phases")
    records, pins, lifetimes = {}, {}, set()
    if len(entries) >= 4:
        prior = {role: (Path(path).resolve(), sha) for role, path, sha in entries[:4]}
        records, pins, lifetimes, derivative, request = reopen_evidence(
            requests, prior, Path(custody["candidate"]["native_locator"])
        )
    if len(entries) >= 5 or args.reopen_input is not None:
        if len(entries) < 4 or not args.reopen_input or not args.reopen_sha256:
            raise ValueError("pinned reopen input requires four prior records")
        reopen = Path(args.reopen_input).resolve()
        raw, _ = read_pinned(
            reopen / "ReopenInput.json",
            args.reopen_sha256,
            EXPECTATION_LIMIT,
            "reopen input",
        )
        handoff = read_record(raw)
        if (
            handoff["schema"] != "kit.sw2026.owner-measurement-reopen-input.v1"
            or handoff["stage"] != "awaiting_fresh_reopen"
            or handoff["write_verification"] != {"status": "pending"}
            or handoff["phase_inputs"] != phase_pin
        ):
            raise ValueError("reopen input does not bind pending phase inputs")
        if handoff["observations"] != pins or handoff["derivative"] != derivative:
            raise ValueError("reopen prior evidence differs")
        actual = read_record(
            read_artifact(
                reopen,
                handoff["reopen_request"],
                "CandidateReopen.json",
                EXPECTATION_LIMIT,
            )
        )
        if canonical_json(actual) != canonical_json(request):
            raise ValueError("reopen request differs")
        requests["CandidateReopen"] = request
    for role, path, sha in entries[4:] if len(entries) >= 4 else entries:
        request = requests["ControlAfter" if role == "FinalControl" else role]
        record, pin, life = observation(Path(path).resolve(), sha, request)
        if life in lifetimes:
            raise ValueError("reused process identity")
        lifetimes.add(life)
        records[role], pins[role] = record, pin
    if any(
        {"save_status", "derivative_sha256"} & row.keys()
        for role, row in records.items()
        if role != "CandidateGenerated"
    ):
        raise ValueError("unexpected save in a read-only observation")
    custody_pins = verify_workers(records, pins, requests)
    identities = [records[role]["oracle_identity"] for role in records]
    if identities:
        builds = {(p["sha256"], p["build"], p["revision"]) for p in identities}
        if len(builds) != 1 or any(
            type(p[k]) is not str or not p[k] for p in identities for k in ("build", "revision")
        ):
            raise ValueError("process build identity differs")
    intervals = [
        (
            int(records[r]["oracle_identity"]["started"].removeprefix("windows:")),
            records[r]["exit"]["exit_filetime"],
        )
        for r in records
    ]
    if any(left[1] >= right[0] for left, right in zip(intervals, intervals[1:])):
        raise ValueError("process phases are overlapping or out of order")
    result = phase_decision(len(entries), requests, reopen_ready=args.reopen_input is not None)
    return (result, phase_pin, pins, custody_pins, requests) if include_evidence else result


def phase_decision(count, requests, *, reopen_ready):
    completed = list(ORDER[:count])
    next_role = ORDER[count] if count < len(ORDER) else None
    if next_role == "CandidateReopen" and not reopen_ready:
        return {
            "status": "prepare_reopen_input",
            "completed": completed,
            "write_verification": "pending",
        }
    return {
        "status": "phase_ready" if next_role else "observations_complete_pending_owner_review",
        "completed": completed,
        "next_phase": next_role,
        "request": requests.get("ControlAfter" if next_role == "FinalControl" else next_role),
        "write_verification": "pending",
    }


def sequence(args):
    prior_path, prior_sha = args.prior_decision, args.prior_sha256
    if (prior_path is None) != (prior_sha is None):
        raise ValueError("prior decision and independent digest must be supplied together")
    result, phase, pins, custody, requests = select(args, include_evidence=True)
    entries = args.record or []
    rows = [
        {
            "role": role,
            "request": requests["ControlAfter" if role == "FinalControl" else role],
            "record": pins[role],
            "custody": custody[role],
        }
        for role, _, _ in entries
    ]
    prior_pin = None
    if prior_path is None:
        if entries:
            raise ValueError("a new sequence must begin before the first observation")
    else:
        require_sha256(prior_sha, "prior decision")
        raw, prior_pin = read_pinned(
            Path(prior_path).resolve(), prior_sha, EXPECTATION_LIMIT, "prior decision"
        )
        prior = read_record(raw)
        if (
            type(prior) is not dict
            or set(prior) != {"schema", "phase_inputs", "previous", "observations", "decision"}
            or prior["schema"] != "kit.sw2026.writer-sequence-decision.v1"
            or prior["phase_inputs"] != phase
            or type(prior["observations"]) is not list
            or type(prior["decision"]) is not dict
        ):
            raise ValueError("invalid prior sequence decision")
        count = len(prior["observations"])
        if count > len(ORDER) or len(rows) not in (count, count + 1) or rows[:count] != prior["observations"]:
            raise ValueError("prior sequence observations differ or are incomplete")
        if prior["decision"].get("completed") != list(ORDER[:count]):
            raise ValueError("prior sequence decision is inconsistent")
        last = prior["decision"]
        if len(rows) > count:
            if (
                last.get("status") != "phase_ready"
                or last.get("next_phase") != ORDER[count]
                or canonical_json(last.get("request")) != canonical_json(rows[count]["request"])
            ):
                raise ValueError("prior decision does not permit this observation")
        elif last != result and not (
            count == 4
            and last.get("status") == "prepare_reopen_input"
            and result.get("next_phase") == "CandidateReopen"
        ):
            raise ValueError("prior decision cannot be replaced")
    decision = {
        "schema": "kit.sw2026.writer-sequence-decision.v1",
        "phase_inputs": phase,
        "previous": prior_pin,
        "observations": rows,
        "decision": result,
    }
    output = Path(args.sequence_output).absolute()
    if output.is_symlink() or output.exists():
        raise FileExistsError("sequence output already exists")
    with TemporaryDirectory(prefix=".writer-sequence-", dir=output.parent) as temp:
        staging = Path(temp) / "decision"
        staging.mkdir()
        raw_decision = canonical_json(decision)
        if len(raw_decision) > EXPECTATION_LIMIT:
            raise ValueError("decision exceeds the replay size limit")
        pin = write_artifact(staging, "Decision.json", raw_decision)
        sync_directory(staging)
        if select(args, include_evidence=True) != (result, phase, pins, custody, requests):
            raise ValueError("sequence evidence changed during publication")
        if prior_path is not None:
            read_pinned(Path(prior_path).resolve(), prior_sha, EXPECTATION_LIMIT, "prior decision")
        exclusive_rename(staging, output)
        sync_directory(output.parent)
    return dict(result, sequence_decision={**pin, "path": str(output / "Decision.json")})


def main():
    p = argparse.ArgumentParser(description="Identify the next writer phase without launching it")
    p.add_argument("--phase-inputs", required=True)
    p.add_argument("--phase-sha256", required=True)
    p.add_argument("--record", nargs=3, action="append", metavar=("ROLE", "PATH", "SHA256"))
    p.add_argument("--reopen-input")
    p.add_argument("--reopen-sha256")
    p.add_argument("--sequence-output")
    p.add_argument("--prior-decision")
    p.add_argument("--prior-sha256")
    args = p.parse_args()
    try:
        if not args.sequence_output and (args.prior_decision or args.prior_sha256):
            raise ValueError("prior sequence decision requires sequence output")
        result = sequence(args) if args.sequence_output else select(args)
        print(
            json.dumps(
                dict(result, capture_authorized=False),
                sort_keys=True,
                allow_nan=False,
            )
        )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        ArithmeticError,
        RuntimeError,
        AttributeError,
    ) as e:
        print("held: " + str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
