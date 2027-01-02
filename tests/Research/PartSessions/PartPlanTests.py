from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath
from typing import cast as CastValue
from zlib import ZLIB_RUNTIME_VERSION as DeflateRuntime

from tests.Research.PartSessions.RunPartBatch import RunPartBatch


# a selected request must include every requested compressor even when one packet is otherwise complete
def CheckPartPlan(TmpPath: FilePath) -> None:
    Packet = ("--packet", str(TmpPath))
    Prepared = RunPartBatch("prepare", *Packet)
    if DeflateRuntime not in ("1.3.1", "1.3.1.zlib-ng"):
        assert (
            Prepared.returncode != 0 and "no request uses compressor" in Prepared.stderr
        )
        return
    assert Prepared.returncode == 0, Prepared.stderr
    Partial = RunPartBatch("plan", *Packet, "--only", "circle-gamma")
    assert Partial.returncode != 0 and "files are missing" in Partial.stderr
    Selected = (
        "line-boss-forward" if DeflateRuntime == "1.3.1" else "circle-alpha-zlib-ng"
    )
    Options = ("plan", *Packet, "--only", Selected)
    Planned = RunPartBatch(*Options)
    assert Planned.returncode == 0, Planned.stderr
    assert LoadJson(Planned.stdout)["files"] == 1
    Manifest = TmpPath / DeflateRuntime / "Packet.json"
    Record = CastValue(dict[str, object], LoadJson(Manifest.read_bytes()))
    Cases = CastValue(list[dict[str, object]], Record["cases"])
    Cases.append(Cases[0])
    _ = Manifest.write_text(DumpJson(Record), encoding="utf-8")
    Duplicate = RunPartBatch(*Options)
    assert Duplicate.returncode != 0 and "duplicate part" in Duplicate.stderr
    _ = Cases.pop()
    Entry = next(Value for Value in Cases if Value["id"] == Selected)
    CastValue(dict[str, object], Entry["expected"])["volume_mm3"] = 0
    _ = Manifest.write_text(DumpJson(Record), encoding="utf-8")
    Altered = RunPartBatch(*Options)
    assert Altered.returncode != 0 and "differ from the design" in Altered.stderr
