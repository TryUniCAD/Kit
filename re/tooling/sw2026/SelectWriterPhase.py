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


def select(args):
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
    if len(entries) > len(ORDER) or [item[0] for item in entries] != list(
        ORDER[: len(entries)]
    ):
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
    verify_workers(records, pins, requests)
    identities = [records[role]["oracle_identity"] for role in records]
    if identities:
        builds = {(p["sha256"], p["build"], p["revision"]) for p in identities}
        if len(builds) != 1 or any(
            type(p[k]) is not str or not p[k]
            for p in identities
            for k in ("build", "revision")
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
    next_role = ORDER[len(entries)] if len(entries) < len(ORDER) else None
    if next_role == "CandidateReopen" and not args.reopen_input:
        return {
            "status": "prepare_reopen_input",
            "completed": list(ORDER[: len(entries)]),
            "write_verification": "pending",
        }
    request = requests.get("ControlAfter" if next_role == "FinalControl" else next_role)
    return {
        "status": "phase_ready"
        if next_role
        else "observations_complete_pending_owner_review",
        "completed": list(ORDER[: len(entries)]),
        "next_phase": next_role,
        "request": request,
        "write_verification": "pending",
    }


def main():
    p = argparse.ArgumentParser(
        description="Identify the next writer phase without launching it"
    )
    p.add_argument("--phase-inputs", required=True)
    p.add_argument("--phase-sha256", required=True)
    p.add_argument(
        "--record", nargs=3, action="append", metavar=("ROLE", "PATH", "SHA256")
    )
    p.add_argument("--reopen-input")
    p.add_argument("--reopen-sha256")
    args = p.parse_args()
    try:
        print(
            json.dumps(
                dict(select(args), capture_authorized=False),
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
