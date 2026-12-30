import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

import convert.api
import interchange


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


# installed decoder sources may differ from the checkout containing the collector
def decoder_identity():
    identity = hashlib.sha256(Path(__file__).read_bytes())
    for package in (convert, interchange):
        for location in package.__path__:
            root = Path(location)
            for path in sorted(root.rglob("*.py")):
                key = [package.__name__, path.relative_to(root).as_posix(), digest(path)]
                identity.update(json.dumps(key).encode())
    return identity.hexdigest()


# downstream readers accept every successful row so stale evidence must be retired before appending
def resume(output, selected, decoder):
    done = {}
    if not output.exists():
        return done
    with tempfile.NamedTemporaryFile("w", dir=output.parent, delete=False, encoding="utf-8") as target:
        temporary = Path(target.name)
        try:
            with output.open(encoding="utf-8") as previous:
                for line in previous:
                    row = json.loads(line)
                    name = row["file"]
                    if name in selected and "error" not in row:
                        if (name not in done and selected[name] is not None
                                and row.get("source_sha256") == selected[name]
                                and row.get("decoder_sha256") == decoder
                                and isinstance(row.get("rows"), list)):
                            done[name] = selected[name]
                        else:
                            row["error"] = "superseded timeline evidence"
                    target.write(json.dumps(row) + "\n")
            target.close()
            os.replace(temporary, output)
        finally:
            target.close()
            temporary.unlink(missing_ok=True)
    return done


def timeline(name):
    document = convert.api.open_document(name, include_brep=False, include_tessellation=False)
    rows = []
    for index, step in enumerate(document.feature_timeline):
        definition = step.definition
        row = dict(i=index, name=step.name, type=type(definition).__name__)
        data = getattr(definition, "object_data", None)
        if data is not None:
            record = data.get("record_data") or b""
            row.update(cls=data.get("native_class"), props=dict(data.get("properties") or {}),
                       data=base64.b64encode(bytes(record)).decode())
        rows.append(row)
    return rows


def collect(selection, output):
    decoder = decoder_identity()
    selected = {}
    for name in json.loads(selection.read_text(encoding="utf-8")):
        try:
            selected[name] = digest(Path(name))
        except OSError:
            selected[name] = None
    done = resume(output, selected, decoder)
    with output.open("a", encoding="utf-8") as target:
        for name, source in selected.items():
            if name in done:
                continue
            start = time.monotonic()
            try:
                rows = timeline(name)
                if source is None or digest(Path(name)) != source:
                    raise ValueError("source changed during collection")
                result = json.dumps(dict(file=name, seconds=round(time.monotonic() - start, 2),
                                         source_sha256=source, decoder_sha256=decoder, rows=rows))
            except Exception as error:
                result = json.dumps(dict(file=name, error=repr(error)[:300]))
            target.write(result + "\n")
            target.flush()


if __name__ == "__main__":
    collect(Path(sys.argv[1]), Path(sys.argv[2]))
