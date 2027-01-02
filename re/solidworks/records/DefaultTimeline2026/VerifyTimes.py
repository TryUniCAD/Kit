import base64
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CAPTURES = "466dcb172dfa3803463e07ccde963ba01671d200"
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "re/automation")]

from classify import filetime_utc, solidworks_feature_time
from collect import timeline
from SolidworksCensusInputs import capture_inputs, require
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Properties.ReadSummarySave import ReadSummarySave


def check_comments(feature, record, offset, archive, trace, digest):
    source = trace["source"]
    start, end = source["retained_span"]
    require(
        feature["cls"] == "moCommentsFolder_c"
        and record == archive.require(trace["stream"])[start:end],
        "Comments slice changed",
    )
    if digest != source["archive_sha256"]:
        return
    require(
        hashlib.sha256(record).hexdigest() == source["retained_sha256"],
        "P03 trace digest mismatch",
    )
    for word, position in (("filetime_high", offset), ("filetime_low", offset + 4)):
        field = trace["fields"][word]
        require(
            field["encoding"] == "u32le"
            and field["stream_span"] == [start + position, start + position + 4]
            and struct.unpack_from("<I", record, position)[0] == source["values"][word],
            f"P03 {word} mismatch",
        )


def verify():
    spans = json.loads((HERE / "Spans.json").read_bytes())
    trace = json.loads(
        (
            HERE.parents[1] / "WriterResearch/P03CandidateIntent/P03DefaultCommentsTrace.json"
        ).read_bytes()
    )
    fields = {
        (key, span["length"], int(span["kind"].removeprefix("save_filetime@")))
        for key, group in spans.items()
        for span in group
        if span["kind"]
    }
    captures, _ = capture_inputs(ROOT, CAPTURES)
    observed = set()
    rows = []
    skipped = set()
    traced = None
    with TemporaryDirectory() as directory:
        for _, asset, content, _, _ in captures:
            path = Path(directory) / Path(asset["path"]).name
            path.write_bytes(content)
            features = timeline(str(path))
            archive = SldprtArchive.from_bytes(content, asset["path"])
            summary = ReadSummarySave(archive.require("docProps/core.xml"))
            require(summary is not None, "missing UTC save metadata")
            modified = datetime.fromisoformat(summary["modified_utc"])
            for key, length, offset in sorted(fields):
                index, name = key.split(":", 1)
                feature = features[int(index)]
                if feature["name"] != name:
                    skipped.add((asset["sha256"], key))
                    continue
                record = base64.b64decode(feature.get("data", ""), validate=True)
                if len(record) != length:
                    continue
                stamp = solidworks_feature_time(record, offset)
                require(stamp is not None, "feature timestamp outside datetime range")
                low_first = filetime_utc(struct.unpack_from("<Q", record, offset)[0])
                lag = (modified - stamp) // timedelta(microseconds=1)
                alternate = (
                    None
                    if low_first is None
                    else (modified - low_first) // timedelta(microseconds=1)
                )
                if index == "0":
                    check_comments(feature, record, offset, archive, trace, asset["sha256"])
                    require(
                        abs(lag) < 1_000_000, "Comments disagrees with the embedded save second"
                    )
                    if asset["sha256"] == trace["source"]["archive_sha256"]:
                        traced = stamp.isoformat()
                observed.add((key, length, offset))
                rows.append((asset["sha256"], key, length, offset, lag, alternate))
    require(traced and observed == fields, "missing P03 source or timeline span")
    return {
        "capture_revision": CAPTURES,
        "clock": "docProps/core.xml modified_utc",
        "archives": len(captures),
        "groups": len(observed),
        "comments": sum(row[1] == "0:Comments" for row in rows),
        "p03_comments_utc": traced,
        "skipped_names": len(skipped),
        "matched": len(rows),
        "archive_lag_us": [min(row[4] for row in rows), max(row[4] for row in rows)],
        "archive_in_window": sum(0 <= row[4] < 300_000_000 for row in rows),
        "windows_in_window": sum(
            row[5] is not None and 0 <= row[5] < 300_000_000 for row in rows
        ),
        "windows_overflow": sum(row[5] is None for row in rows),
        "observations_sha256": hashlib.sha256(
            json.dumps(sorted(rows), separators=(",", ":")).encode()
        ).hexdigest(),
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
