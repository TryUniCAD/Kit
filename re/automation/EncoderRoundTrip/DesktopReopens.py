from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import ExitStack
import hashlib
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


def completed_groups(pool, operation, groups, comparisons):
    pending = {pool.submit(operation, group): group for group in groups}
    while pending:
        done, _ = wait(pending, timeout=1 if comparisons is not None else None, return_when=FIRST_COMPLETED)
        for future in done:
            yield pending.pop(future), future.result()
        if comparisons is not None:
            comparisons.advance()


def prepare_reopens(
    session, samples, workers, reopen_group_size, editor_group_size=1, comparison_workers=1, *, comparison_capacity=None
):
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

    collected = []
    with ExitStack() as stack:
        pool = stack.enter_context(ThreadPoolExecutor(max_workers=workers))
        comparisons = (
            stack.enter_context(ComparisonQueue(samples, comparison_workers, comparison_capacity))
            if comparison_workers > 1 and samples
            else None
        )
        initial_by_index = {}
        for indexes, observations in completed_groups(
            pool, initial, chunks(list(range(len(samples))), editor_group_size), comparisons
        ):
            for idx, pair in zip(indexes, observations, strict=True):
                initial_by_index[idx] = pair
                if comparisons is not None:
                    comparisons.submit(idx, *pair, original=True)
        initial_results = [initial_by_index[idx] for idx in range(len(samples))]
        editor_pids = {record["pid"] for _, record in initial_results}
        editors_ended = max((record["process_lifetime"]["ended"] for _, record in initial_results), default=0)
        for idx, (folder, record) in enumerate(initial_results):
            prefix = "edit-" if editor_group_size == 1 else f"{Path(record['editor_source']).stem}-edit-"
            for edit_index, edit in enumerate(record["edits"]):
                if edit["saved"] != f"{prefix}{edit_index}.SLDPRT":
                    raise ValueError("invalid saved edit identity")
                saved = folder / edit["saved"]
                collected.append((idx, edit_index, saved, FileHash(saved)))

        def reopen(group):
            requests = [
                {
                    "source": f"Part{i:04}Edit{j:02}.SLDPRT",
                    "role": "control",
                    "configuration": samples[i].get("configuration"),
                    "source_sha256": digest,
                }
                for i, j, _, digest in group
            ]
            observations = group_observations(session, "reopen", requests, [value[2] for value in group])
            reopened = []
            for (i, j, _, _), (folder, result) in zip(group, observations, strict=True):
                life = result["process_lifetime"]
                if life["started"] < editors_ended or life["pid"] in editor_pids:
                    raise ValueError("saved edit lacks independent fresh-process measurement")
                reopened.append(
                    (
                        i,
                        j,
                        folder,
                        {
                            **result,
                            "reopen_session": result["nonce"],
                            "reopen_source": result["group_source"],
                        },
                    )
                )
            return reopened

        reopened = {}
        for _, observations in completed_groups(pool, reopen, chunks(collected, reopen_group_size), comparisons):
            for idx, edit_index, folder, record in observations:
                reopened[idx, edit_index] = folder, record
                if comparisons is not None:
                    comparisons.submit(idx, folder, record, original=False)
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
