import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from CatalogueReplay import json_bytes


def publish_failures(destination, ordered):
    preview = None
    count = 0
    with NamedTemporaryFile(dir=destination.parent, delete=False) as output:
        temporary = Path(output.name)
    try:
        with temporary.open("wb") as stream:
            for key, group in ordered:
                for case, members in sorted(group["cases"].items()):
                    for member in sorted(members, key=lambda item: (item["file"], item["sha256"])):
                        for failure in member["failures"]:
                            row = {"case": case, "file": member["file"], "source_sha256": member["sha256"],
                                   "group": key, **failure}
                            stream.write(json_bytes(row).rstrip(b"\n") + b"\n")
                            count += 1
                            if preview is None:
                                preview = row
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
    return {"failure_report": str(destination), "observations": count, "first_failure": preview}
