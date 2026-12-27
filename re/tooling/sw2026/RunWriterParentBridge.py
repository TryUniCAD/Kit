# SPDX-License-Identifier: MIT
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType, SimpleNamespace
from typing import Mapping

from ObserveEncoderRoundTrip import run_phase
from PrepareWriterReopenInput import EXPECTATION_LIMIT, canonical_json, read_pinned, read_record
from RunWriterSequence import content_pin, retained_record, run_sequence
from SelectWriterPhase import ORDER


@dataclass(frozen=True)
class Dispatch:
    role: str
    target: Path
    request: bytes
    decision: Mapping[str, str | int]


def run_parent_sequence(phase_inputs, phase_sha256, output, *, root, admit, observe=None):
    if not callable(admit):
        raise TypeError("a caller-owned dispatch admission context is required")
    if observe is None:
        observe = run_phase
    elif not callable(observe):
        raise TypeError("observer must be callable")
    root = Path(root).resolve(strict=True)

    if root != Path(__file__).resolve().parents[3]:
        raise ValueError("observer root differs from the trusted bridge checkout")

    @contextmanager
    def execute(role, request, target, *, decision_pin, start_pin):
        dispatch = Dispatch(role, target, canonical_json(request), MappingProxyType(decision_pin))
        ordinal = ORDER.index(role) + 1

        def check_dispatch():
            raw, current = read_pinned(
                Path(start_pin["path"]), start_pin["sha256"], EXPECTATION_LIMIT, "dispatch start"
            )
            start = read_record(raw)
            if (
                current != start_pin
                or start["event"] != "dispatch_started"
                or start["ordinal"] != ordinal
                or start["role"] != dispatch.role
                or start["target"] != str(dispatch.target)
                or start["request"] != content_pin(dispatch.request)
                or start["decision"] != dispatch.decision
            ):
                raise ValueError("journal start differs from the current dispatch")
            decision = retained_record(dispatch.decision)["decision"]
            if (
                decision["status"] != "phase_ready"
                or decision["next_phase"] != dispatch.role
                or decision["completed"] != list(ORDER[:ordinal - 1])
                or canonical_json(decision["request"]) != dispatch.request
            ):
                raise ValueError("current decision differs from the dispatch")

        check_dispatch()
        with admit(dispatch) as authorized:
            if authorized is not dispatch:
                raise PermissionError(f"dispatch admission refused {role}")
            check_dispatch()
            supplied = read_record(dispatch.request)
            worker_role = "ControlAfter" if role == "FinalControl" else role
            executable = Path(supplied["executable"])
            if supplied["role"] != worker_role or str(executable.resolve(strict=True)) != supplied["executable"]:
                raise ValueError("observer arguments differ from the admitted request")
            args = SimpleNamespace(root=root, executable=executable, executable_sha256=supplied["executable_sha256"])
            recheck_stop = getattr(admit, "recheck_stop", None)
            if recheck_stop is not None:
                recheck_stop()
            outcome = observe(args, target, worker_role, supplied, precreated=True)
            if outcome.get("passed") is not True:
                raise ValueError(f"observer failed for {role}: {outcome.get('error', 'missing success')}")
            yield target / "Record.json", outcome["record_sha256"]
            check_dispatch()

    return run_sequence(phase_inputs, phase_sha256, output, execute, journal=True, pass_dispatch_pins=True)
