# SPDX-License-Identifier: MIT
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType, SimpleNamespace

from EncoderRoundTrip.Artifacts import exists, require_directory
from PrepareWriterReopenInput import (
    EXPECTATION_LIMIT,
    RECORD_LIMIT,
    ReadBytes,
    canonical_json,
    check_directories,
    digest,
    phase_inputs as read_phase_inputs,
    require_sha256,
)
from SelectWriterPhase import ORDER, phase_decision, select
from WriterAdmission import AdmissionRefused, ExpectedDispatch


# the owner must pass the same frozen inputs to the bridge and ledger
@dataclass(frozen=True)
class OwnerExpectations:
    phase_inputs: Path
    phase_sha256: str
    output: Path
    expected_for_role: Callable[[str], ExpectedDispatch]
    check_freshness: Callable[[str, str], bool]


# relative paths or redirected ancestry would let the working directory change authorization
def _owner_path(value):
    path = Path(value)
    if not path.is_absolute() or path != path.resolve():
        raise ValueError(f"owner path must be absolute and canonical: {path}")
    check_directories(path)
    return path


# content and location both matter because sequence history links the full pin
def _pin(path, raw):
    return {"path": str(path), "sha256": digest(raw), "bytes": len(raw)}


# the bridge publishes an extra decision after the fourth observation prepares a reopen
def _decision_paths(output, completed):
    counts = list(range(completed + 1))
    if completed >= 4:
        counts.insert(4, 4)
    return [
        (output / f"Decision{number:02d}", count, number >= 5)
        for number, count in enumerate(counts)
    ]


# directory discovery supplies the target independently of the object seeking admission
def _role_directories(children, completed):
    targets = []
    for role in ORDER[: completed + 1]:
        matches = [path for path in children if path.name.casefold().startswith(role.casefold() + "-")]
        if len(matches) != 1:
            raise AdmissionRefused(f"expected one {role} target in the authorized output")
        target = matches[0]
        if not target.name.startswith(role + "-") or target.name == role + "-":
            raise AdmissionRefused(f"invalid {role} target name")
        require_directory(target)
        targets.append(target)
    if next(targets[-1].iterdir(), None) is not None:
        raise AdmissionRefused("current phase target must be empty")
    return targets


# a retained decision has authority only when the selector can reproduce its entire chain
def _verify_decisions(paths, phase, rows, requests):
    previous = None
    for directory, count, reopen_ready in paths:
        require_directory(directory)
        path = directory / "Decision.json"
        raw = ReadBytes(path, EXPECTATION_LIMIT)
        expected = canonical_json({
            "schema": "kit.sw2026.writer-sequence-decision.v1",
            "phase_inputs": phase,
            "previous": previous,
            "observations": rows[:count],
            "decision": phase_decision(count, requests, reopen_ready=reopen_ready),
        })
        if raw != expected:
            raise AdmissionRefused(f"selector decision or decision history differs at {directory.name}")
        previous = _pin(path, raw)
    return previous


# replay binds the active dispatch to the offline evidence in the authorized output
def _replay(phases, plan_sha256, output, role):
    if role not in ORDER:
        raise AdmissionRefused("unknown writer role")
    completed = ORDER.index(role)
    check_directories(output)
    require_directory(output)
    children = list(output.iterdir())
    targets = _role_directories(children, completed)
    paths = _decision_paths(output, completed)
    journal = output / "DispatchJournal"
    expected_children = {journal, *targets, *(path for path, _, _ in paths)}
    if any(path not in children for path, _, _ in paths):
        raise AdmissionRefused("required selector decision history is missing")
    require_directory(journal)
    reopen = output / "ReopenInput" if completed >= 4 else None
    reopen_sha256 = None
    if reopen is not None:
        expected_children.add(reopen)
        require_directory(reopen)
        reopen_sha256 = digest(ReadBytes(reopen / "ReopenInput.json", EXPECTATION_LIMIT))
    if set(children) != expected_children:
        raise AdmissionRefused("authorized output contains unexpected sequence artifacts")

    observations = []
    for earlier_role, directory in zip(ORDER[:completed], targets[:-1], strict=True):
        record = directory / "Record.json"
        observations.append((earlier_role, str(record), digest(ReadBytes(record, RECORD_LIMIT))))
    args = SimpleNamespace(
        phase_inputs=str(phases),
        phase_sha256=plan_sha256,
        record=observations,
        reopen_input=str(reopen) if reopen is not None else None,
        reopen_sha256=reopen_sha256,
    )
    decision, phase, records, custody, requests = select(args, include_evidence=True)
    if decision["status"] != "phase_ready" or decision["next_phase"] != role:
        raise AdmissionRefused("selector is not ready for the requested role")
    rows = [
        {
            "role": earlier_role,
            "request": requests[earlier_role],
            "record": records[earlier_role],
            "custody": custody[earlier_role],
        }
        for earlier_role in ORDER[:completed]
    ]
    pin = _verify_decisions(paths, phase, rows, requests)
    return ExpectedDispatch(canonical_json(decision["request"]), targets[-1], MappingProxyType(pin))


# an explicit binding reserves the evidence and destination before sequence artifacts exist
def bind_expectations(*, phase_inputs, phase_sha256, output):
    require_sha256(phase_sha256, "frozen phase inputs")
    phases = _owner_path(phase_inputs)
    output = _owner_path(output)
    require_directory(phases)
    if exists(output):
        raise FileExistsError("authorized output must be fresh")
    plan, _, _ = read_phase_inputs(phases, phase_sha256)
    if any(output.is_relative_to(path) for path in (phases, Path(plan["custody"]["bundle"]))):
        raise ValueError("authorized output must be outside the frozen inputs and measurement bundle")
    if Path(plan["candidate"]["native_locator"]).is_relative_to(output):
        raise ValueError("authorized output must exclude the encoded candidate locator")
    pending = None

    # admission needs fresh filesystem evidence for each requested ledger role
    def expected_for_role(role):
        nonlocal pending
        pending = None
        try:
            expected = _replay(phases, phase_sha256, output, role)
        except AdmissionRefused:
            raise
        except (OSError, ValueError, TypeError, KeyError, ArithmeticError, RuntimeError) as error:
            raise AdmissionRefused(f"cannot verify owner expectation for {role}: {error}") from error
        pending = role, expected
        return expected

    # replay again before the ledger commits so a changed expectation cannot spend the allowance
    def check_freshness(plan_sha256, role):
        nonlocal pending
        previous = pending
        pending = None
        if plan_sha256 != phase_sha256 or previous is None or previous[0] != role:
            return False
        try:
            return expected_for_role(role) == previous[1]
        finally:
            pending = None

    return OwnerExpectations(phases, phase_sha256, output, expected_for_role, check_freshness)
