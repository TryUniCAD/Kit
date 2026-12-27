# SPDX-License-Identifier: MIT

from PrepareWriterReopenInput import EXPECTATION_LIMIT, canonical_json, read_pinned, read_record, require_sha256
from SelectWriterPhase import ORDER, phase_decision


MAX_HISTORY_DECISIONS = 32


def read_step(path, sha256, phase, rows, requests):
    raw, pin = read_pinned(path, sha256, EXPECTATION_LIMIT, "sequence decision")
    proof = read_record(raw)
    if (
        set(proof) != {"schema", "phase_inputs", "previous", "observations", "decision"}
        or proof["schema"] != "kit.sw2026.writer-sequence-decision.v1"
        or canonical_json(proof["phase_inputs"]) != canonical_json(phase)
        or type(proof["observations"]) is not list
        or type(proof["decision"]) is not dict
    ):
        raise ValueError("invalid sequence decision schema or phase custody")
    count = len(proof["observations"])
    if count > len(ORDER) or canonical_json(proof["observations"]) != canonical_json(rows[:count]):
        raise ValueError("sequence decision observations differ from the verified prefix")
    waiting = count == 4 and proof["decision"].get("status") == "prepare_reopen_input"
    decision = phase_decision(count, requests, reopen_ready=not waiting)
    if canonical_json(proof["decision"]) != canonical_json(decision):
        raise ValueError("sequence decision differs from the expected phase state")
    return proof["previous"], pin, decision


def verify_transition(earlier, later):
    count = len(earlier["completed"])
    next_count = len(later["completed"])
    if next_count == count + 1 and earlier["status"] == "phase_ready":
        return
    if next_count == count and (
        earlier == later
        or earlier["status"] == "prepare_reopen_input" and later["status"] == "phase_ready"
    ):
        return
    raise ValueError("invalid sequence decision transition")


def replay_history(paths, root_sha256, final_sha256, phase, rows, requests, *, require_reopen_transition=False):
    if not len(ORDER) + 1 <= len(paths) <= MAX_HISTORY_DECISIONS or len(set(paths)) != len(paths):
        raise ValueError("sequence history requires seven to 32 distinct decision paths")
    if any(not path.is_absolute() or ".." in path.parts or path.name != "Decision.json" for path in paths):
        raise ValueError("sequence history requires absolute Decision.json paths")
    require_sha256(root_sha256, "root sequence decision")
    require_sha256(final_sha256, "final sequence decision")

    previous, final_pin, later = read_step(paths[-1], final_sha256, phase, rows, requests)
    if later["status"] != "observations_complete_pending_owner_review":
        raise ValueError("final sequence decision requires all six observations")
    history = [final_pin]
    reopen_prepared = False
    for path in reversed(paths[:-1]):
        if (
            type(previous) is not dict
            or set(previous) != {"path", "sha256", "bytes"}
            or previous["path"] != str(path)
            or type(previous["bytes"]) is not int
            or not 1 <= previous["bytes"] <= EXPECTATION_LIMIT
        ):
            raise ValueError("sequence predecessor pin does not match the supplied history")
        require_sha256(previous["sha256"], "sequence predecessor")
        if path == paths[0] and previous["sha256"] != root_sha256:
            raise ValueError("sequence predecessor differs from the independent root digest")
        expected_pin = previous
        previous, pin, earlier = read_step(path, expected_pin["sha256"], phase, rows, requests)
        if pin != expected_pin:
            raise ValueError("sequence predecessor byte count differs")
        history.append(pin)
        verify_transition(earlier, later)
        reopen_prepared |= earlier["status"] == "prepare_reopen_input" and later.get("next_phase") == "CandidateReopen"
        later = earlier
    if previous is not None or later["completed"]:
        raise ValueError("root sequence decision must start before the first observation")
    if require_reopen_transition and not reopen_prepared:
        raise ValueError("sequence history lacks the reopen-preparation transition")
    return tuple(reversed(history))


def verify_history(paths, root_sha256, final_sha256, phase, rows, requests, *, require_reopen_transition=False):
    history = replay_history(
        paths, root_sha256, final_sha256, phase, rows, requests,
        require_reopen_transition=require_reopen_transition,
    )
    return history[0], history[-1]
