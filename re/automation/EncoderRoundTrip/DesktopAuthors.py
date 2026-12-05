from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from itertools import islice
from pathlib import PureWindowsPath
from threading import Event

from NativeAcceptance.Records import FileHash


def completed_jobs(pool, submit, requests, width, stopped):
    if stopped is None:
        stopped = Event()
    requests = iter(requests)
    if stopped.is_set():
        return
    pending = {submit(pool, item): item for item in islice(requests, width)}
    try:
        while pending and not stopped.is_set():
            finished, _ = wait(pending, return_when=FIRST_COMPLETED)
            for job in finished:
                if stopped.is_set():
                    return
                yield pending.pop(job), job
                if not stopped.is_set():
                    for replacement in islice(requests, 1):
                        pending[submit(pool, replacement)] = replacement
    finally:
        for job in pending:
            job.cancel()


def build_controls(session, items, template, workers, group_size, *, on_group=None, stopped=None):
    if not items or not 1 <= workers <= 32 or not 1 <= group_size <= 32:
        raise ValueError("expected authoring requests, 1–32 workers and 1–32 documents per builder")
    names = [item["name"] for item in items]
    if any(PureWindowsPath(name).name != name or not name.endswith(".SLDPRT") for name in names):
        raise ValueError("authoring requires local SOLIDWORKS part filenames")
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError("authoring requires distinct native control filenames")

    def author(group):
        folder, record = session.run({"operation": "author", "items": group, "template": str(template)})
        if record["documents_at_stop"] != len(group) or len(record["observations"]) != len(group):
            raise ValueError("authoring evidence does not cover every retained control")
        paths = {item["name"]: folder / item["name"] for item in group}
        files = [{"name": name, "sha256": FileHash(path)} for name, path in paths.items()]
        return paths, {**record, "folder": str(folder), "files": files}

    groups = [items[start : start + group_size] for start in range(0, len(items), group_size)]
    paths = {}
    evidence = []
    width = min(workers, len(groups))
    with ThreadPoolExecutor(max_workers=width) as pool:
        if on_group is None:
            for authored, record in pool.map(author, groups):
                paths.update(authored)
                evidence.append(record)
        else:
            records = {}
            for (index, _), job in completed_jobs(
                pool, lambda pool, request: pool.submit(author, request[1]), enumerate(groups), width, stopped
            ):
                authored, record = job.result()
                paths.update(authored)
                records[index] = record
                on_group(authored, record)
            evidence = [record for _, record in sorted(records.items())]
    return paths, evidence
