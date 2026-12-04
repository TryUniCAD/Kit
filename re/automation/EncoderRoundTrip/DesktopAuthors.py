from concurrent.futures import ThreadPoolExecutor
from pathlib import PureWindowsPath

from NativeAcceptance.Records import FileHash


def build_controls(session, items, template, workers, group_size):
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
    with ThreadPoolExecutor(max_workers=min(workers, len(groups))) as pool:
        for authored, record in pool.map(author, groups):
            paths.update(authored)
            evidence.append(record)
    return paths, evidence
