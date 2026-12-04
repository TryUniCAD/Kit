from concurrent.futures import ThreadPoolExecutor
import hashlib

from NativeAcceptance.Records import ReadBytes


def prepare_reopens(session, samples, workers, size):
    def initial(sample):
        data = sample["load"]()
        if hashlib.sha256(data).hexdigest() != sample["sha256"]:
            raise ValueError("candidate bytes differ from the batch input")
        return next(
            session.measure("solidworks", None, data, ".SLDPRT", "candidate", sample.get("configuration"))
        )

    collected = []
    total_bytes = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        initial_results = list(pool.map(initial, samples))
        for idx, (folder, record) in enumerate(initial_results):
            for edit_index, edit in enumerate(record["edits"]):
                if edit["saved"] != f"edit-{edit_index}.SLDPRT":
                    raise ValueError("invalid saved edit identity")
                data = ReadBytes(folder / edit["saved"])
                total_bytes += len(data)
                if total_bytes > 256 * 1024 * 1024:
                    raise ValueError("saved edits exceed desktop batch memory budget")
                collected.append((idx, edit_index, data))

        def reopen(group):
            requests = [
                {
                    "source": f"Part{i:04}Edit{j:02}.SLDPRT",
                    "role": "control",
                    "configuration": samples[i].get("configuration"),
                    "source_sha256": hashlib.sha256(data).hexdigest(),
                }
                for i, j, data in group
            ]
            folder, result = session.run(
                {"operation": "reopen", "items": requests}, reopen_inputs=[v[2] for v in group]
            )
            records = []
            for (i, j, _), req, obs in zip(group, requests, result["observations"], strict=True):
                life = result["process_lifetime"]
                if life["started"] < initial_results[i][1]["process_lifetime"]["ended"] or any(
                    life["pid"] == orig["pid"] for _, orig in initial_results
                ):
                    raise ValueError("saved edit lacks independent fresh-process measurement")
                records.append(
                    (
                        i,
                        j,
                        folder,
                        {
                            **obs,
                            "pid": result["pid"],
                            "process_lifetime": life,
                            "documents_at_stop": result["documents_at_stop"],
                            "document_count_basis": result["document_count_basis"],
                            "documents_after": result["documents_after"],
                            "source_sha256": req["source_sha256"],
                            "reopen_session": result["nonce"],
                            "reopen_source": req["source"],
                        },
                    )
                )
            return records

        groups = [collected[i : i + size] for i in range(0, len(collected), size)]
        reopened = {(i, j): (folder, rec) for rows in pool.map(reopen, groups) for i, j, folder, rec in rows}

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

        return measured

    return for_case
