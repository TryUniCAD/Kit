from collections import deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import ExitStack
from dataclasses import dataclass
import hashlib
from itertools import count
from pathlib import Path

from EncoderRoundTrip.DesktopComparisons import ComparisonQueue, observation_key
from NativeAcceptance.Records import FileHash


def chunks(values, size):
    return [values[index : index + size] for index in range(0, len(values), size)]


def group_observations(session, operation, requests, inputs):
    folder, result = session.run({"operation": operation, "items": requests}, inputs=inputs)
    if result["documents_at_stop"] != len(requests):
        raise ValueError("native group did not retain every planned document")
    shared = {
        key: result[key]
        for key in ("pid", "process_lifetime", "documents_at_stop", "document_count_basis", "documents_after")
    }
    for request, observed in zip(requests, result["observations"], strict=True):
        if (
            observed["group_source"] != request["source"]
            or observed["source_sha256"] != request["source_sha256"]
            or observed["requested_configuration"] != request.get("configuration")
        ):
            raise ValueError("native group returned a different case identity")
        yield folder, {**observed, **shared, "nonce": result["nonce"]}


@dataclass(frozen=True)
class SavedEdit:
    case_index: int
    edit_index: int
    path: Path
    digest: str
    editor_pid: int
    editor_session: str
    editor_ended: float


def confirmed_lifetime(observation):
    life = observation["process_lifetime"]
    if (
        life.get("exit_observed") is not True or life.get("forced_stop") is not True
        or life["pid"] != observation["pid"] or life["ended"] < life["started"]
    ):
        raise ValueError("native verification process exit was not confirmed")
    return life


def saved_edits(index, folder, observation, editor_group_size):
    life = confirmed_lifetime(observation)
    prefix = "edit-" if editor_group_size == 1 else f"{Path(observation['editor_source']).stem}-edit-"
    for edit_index, edit in enumerate(observation["edits"]):
        if edit["saved"] != f"{prefix}{edit_index}.SLDPRT":
            raise ValueError("invalid saved edit identity")
        path = folder / edit["saved"]
        yield SavedEdit(
            index, edit_index, path, FileHash(path),
            life["pid"], observation["editor_session"], life["ended"],
        )


def verification_groups(stack, initial, reopen, groups, workers, reopen_size, editor_size, comparisons, schedule):
    editor_pool = stack.enter_context(ThreadPoolExecutor(max_workers=workers))
    pipelined = schedule == "staggered" and workers > 1
    reopen_pool = stack.enter_context(ThreadPoolExecutor(max_workers=workers)) if pipelined else editor_pool
    remaining = deque(groups)
    ready = deque()
    editing = {}
    reopening = {}
    initial_by_index = {}
    reopened = {}
    registered = {}
    by_nonce = {}
    group_ids = count()
    phased_ordered = False

    def register(phase, group, observation):
        life = confirmed_lifetime(observation)
        pid = life["pid"]
        nonce = observation["nonce"]
        identity = phase, group, nonce
        if not nonce or registered.setdefault(pid, identity) != identity:
            raise ValueError("native verification process identity was reused")
        if by_nonce.setdefault(nonce, pid) != pid:
            raise ValueError("native verification session identity was reused")

    try:
        while remaining or ready or editing or reopening:
            while remaining and len(editing) < workers:
                group = remaining.popleft()
                editing[editor_pool.submit(initial, group)] = group, next(group_ids)
            editors_remaining = bool(remaining or editing)
            if pipelined or not editors_remaining:
                if not pipelined and not phased_ordered:
                    ready = deque(sorted(ready, key=lambda edit: (edit.case_index, edit.edit_index)))
                    phased_ordered = True
                while ready and len(reopening) < workers:
                    if pipelined and editors_remaining and reopening and len(ready) < reopen_size:
                        break
                    group = [ready.popleft() for _ in range(min(reopen_size, len(ready)))]
                    reopening[reopen_pool.submit(reopen, group)] = next(group_ids)

            done, _ = wait(
                {*editing, *reopening}, timeout=1 if comparisons is not None else None,
                return_when=FIRST_COMPLETED,
            )
            for future in sorted(done, key=lambda job: job not in editing):
                if future in editing:
                    indexes, group_id = editing.pop(future)
                    for idx, pair in zip(indexes, future.result(), strict=True):
                        folder, record = pair
                        register("editor", group_id, record)
                        initial_by_index[idx] = pair
                        ready.extend(saved_edits(idx, folder, record, editor_size))
                        if comparisons is not None:
                            comparisons.submit(idx, folder, record, original=True)
                else:
                    group_id = reopening.pop(future)
                    for idx, edit_index, folder, record in future.result():
                        register("reopen", group_id, record)
                        reopened[idx, edit_index] = folder, record
                        if comparisons is not None:
                            comparisons.submit(idx, folder, record, original=False)
            if comparisons is not None:
                comparisons.advance()
    finally:
        for future in (*editing, *reopening):
            future.cancel()
    return initial_by_index, reopened


def prepare_reopens(
    session, samples, workers, reopen_group_size, editor_group_size=1, comparison_workers=1, *,
    comparison_capacity=None, schedule="staggered",
):
    if schedule not in ("staggered", "phased"):
        raise ValueError("native verification schedule must be staggered or phased")
    if reopen_group_size < 1 or editor_group_size < 1:
        raise ValueError("native verification group sizes must be positive")
    if callable(comparison_workers) and comparison_capacity is None:
        comparison_capacity = comparison_workers
        comparison_workers = 32
    if not 1 <= comparison_workers <= 32:
        raise ValueError("offline comparison width must be between 1 and 32")

    def initial(group):
        inputs = []
        requests = []
        for index in group:
            sample = samples[index]
            if editor_group_size > 1 and sample.get("source_path") is not None:
                inputs.append(sample["source_path"])
            else:
                data = sample["load"]()
                if hashlib.sha256(data).hexdigest() != sample["sha256"]:
                    raise ValueError("candidate bytes differ from the batch input")
                inputs.append(data)
            requests.append(
                {
                    "source": f"Part{index:04}Source.SLDPRT",
                    "role": "candidate",
                    "configuration": sample.get("configuration"),
                    "source_sha256": sample["sha256"],
                }
            )
        if editor_group_size == 1:
            folder, result = next(
                session.measure(
                    "solidworks", None, inputs[0], ".SLDPRT", "candidate", requests[0]["configuration"]
                )
            )
            return [(folder, {**result, "editor_source": "source.SLDPRT", "editor_session": result["nonce"]})]
        return [
            (folder, {**result, "editor_session": result["nonce"], "editor_source": result["group_source"]})
            for folder, result in group_observations(session, "edit", requests, inputs)
        ]

    def reopen(group):
        requests = [
            {
                "source": f"Part{edit.case_index:04}Edit{edit.edit_index:02}.SLDPRT",
                "role": "control",
                "configuration": samples[edit.case_index].get("configuration"),
                "source_sha256": edit.digest,
            }
            for edit in group
        ]
        observations = group_observations(session, "reopen", requests, [edit.path for edit in group])
        reopened = []
        for edit, (folder, result) in zip(group, observations, strict=True):
            life = confirmed_lifetime(result)
            if life["started"] < edit.editor_ended or life["pid"] == edit.editor_pid or result["nonce"] == edit.editor_session:
                raise ValueError("saved edit lacks independent fresh-process measurement")
            reopened.append((
                edit.case_index, edit.edit_index, folder,
                {
                    **result,
                    "reopen_session": result["nonce"],
                    "reopen_source": result["group_source"],
                    "editor_exit_proof": {
                        "pid": edit.editor_pid, "session": edit.editor_session, "ended": edit.editor_ended,
                    },
                },
            ))
        return reopened

    with ExitStack() as stack:
        comparisons = (
            stack.enter_context(ComparisonQueue(samples, comparison_workers, comparison_capacity))
            if comparison_workers > 1 and samples
            else None
        )
        initial_by_index, reopened = verification_groups(
            stack, initial, reopen, chunks(list(range(len(samples))), editor_group_size),
            workers, reopen_group_size, editor_group_size, comparisons, schedule,
        )
        initial_results = [initial_by_index[idx] for idx in range(len(samples))]
        comparison_results = comparisons.finish() if comparisons is not None else None

    def for_case(idx):
        edit_index = 0

        def measured(application, availability, payload, suffix, role, configuration=None):
            nonlocal edit_index
            if role == "candidate":
                pair = initial_results[idx]
            else:
                pair = reopened[idx, edit_index]
                edit_index += 1
            if pair[1]["source_sha256"] != hashlib.sha256(payload).hexdigest() or configuration != samples[
                idx
            ].get("configuration"):
                raise ValueError("native result does not bind this case")
            yield pair

        if comparison_results is not None and samples[idx].get("neutral_path") is None:

            def offline_comparison(payload, result, configuration):
                if configuration != samples[idx].get("configuration"):
                    raise ValueError("offline comparison configuration differs from the native request")
                key = observation_key(hashlib.sha256(payload).hexdigest(), result, configuration)
                if key not in comparison_results[idx]:
                    raise ValueError("offline comparison does not bind this payload and native observation")
                return comparison_results[idx][key]

            measured.offline_comparison = offline_comparison
        return measured

    return for_case
