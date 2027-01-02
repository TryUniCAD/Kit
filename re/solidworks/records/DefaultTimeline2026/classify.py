import base64
import collections
from datetime import UTC, datetime, timedelta
import json
import os
import re
import struct
import sys


def family(path):
    name = re.sub(r"^P\d+-", "", os.path.basename(path))
    return re.sub(r"\.SLDPRT$", "", name, flags=re.I)


def filetime_utc(ticks):
    try:
        return datetime(1601, 1, 1, tzinfo=UTC) + timedelta(microseconds=ticks // 10)
    except OverflowError:
        return None


# moFeature_c writes high at 0x4bb111a8 then low at 0x4bb111b7 (WriterResearch/CmgrOpening.md).
def solidworks_feature_time(record, offset):
    high_word, low_word = struct.unpack_from("<II", record, offset)
    return filetime_utc((high_word << 32) | low_word)


def time_candidate(items, start, end, length):
    for offset in range(max(0, start - 4), min(end + 1, length - 7)):
        matches = 0
        for path, _, record in items[:60]:
            stamp = solidworks_feature_time(record, offset)
            modified = datetime.fromtimestamp(os.path.getmtime(path), UTC)
            if stamp is not None and 0 <= (modified - stamp).total_seconds() < 300:
                matches += 1
        if matches >= 55:
            return f"save_filetime@{offset}"
    return None


def classify(parts):
    report = {}
    for index in range(18):
        groups = collections.defaultdict(list)
        for part in parts:
            if len(part["rows"]) > index:
                record = base64.b64decode(part["rows"][index].get("data", ""))
                groups[len(record)].append((part["file"], family(part["file"]), record))
        spans = []
        for length, items in sorted(groups.items()):
            runs = []
            for pos in range(length):
                if len({record[pos] for _, _, record in items}) < 2:
                    continue
                if runs and pos <= runs[-1][1] + 2:
                    runs[-1][1] = pos
                else:
                    runs.append([pos, pos])
            for start, end in runs:
                values = collections.defaultdict(set)
                for _, group, record in items:
                    values[group].add(record[start : end + 1])
                spans.append(
                    dict(
                        length=length,
                        parts=len(items),
                        span=[start, end],
                        kind=time_candidate(items, start, end, length),
                        distinct=len({record[start : end + 1] for _, _, record in items}),
                        families_varying_within=sum(len(v) > 1 for v in values.values()),
                        families=len(values),
                    )
                )
        report[f"{index}:{parts[0]['rows'][index]['name']}"] = spans
    return report


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        report = classify([part for part in map(json.loads, source) if "error" not in part])
    with open(sys.argv[2], "w", encoding="utf-8") as output:
        json.dump(report, output, indent=1)
    for name, spans in report.items():
        print(name)
        for span in spans:
            print("   ", span)
