"""Replay the source challenges from the reader checkout with pinned Git objects."""
import json
import pathlib
import struct
import subprocess
import sys

sys.path.insert(0,str(pathlib.Path("src").resolve()))
from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core.Native import DecodeNative
from convert.adapters.solidworks.Core.Adapter import ParseDisplay, KInformationStream, SketchMarkers

blob="6a4ccc45fd4675fdcfa7a5400eaa770e5384cf8e"
archive=SldprtArchive.from_bytes(subprocess.check_output(["git","cat-file","blob",blob]))
original=archive.streams["Contents/Config-0-ResolvedFeatures"]
label=original.index(b"\xff\xfe\xff\x04E\x00d\x00g\x00e\x00",22788,23314)
cases={
 "control":[],
 "swapped":[(39,"HH",9,8)],
 "same":[(39,"HH",8,8)],
 "outside":[(39,"HH",8,14)],
 "z":[(-48,"d",.001)],
 "point":[(-64,"d",.01)],
 "class":[(-40,"H",0x8123)],
 "interval":[(23,"d",.25)],
 "role":[(22788+27-label,"H",2)],
 "trailer":[(47,"d",0.)],
 "unaltered_sides":[(22788+64-label,"HH",12,13)],
}
for name, edits in cases.items():
    probe=bytearray(original)
    for position,fmt,*values in edits:
        struct.pack_into("<"+fmt,probe,label+position,*values)
    model=DecodeNative(archive.streams["swXmlContents/KeyWords"],bytes(probe),Display=ParseDisplay(archive.get(KInformationStream)))
    sketch=next(s for s in model.sketches if s.object_id==40)
    entities,_=SketchMarkers(sketch,set(),{})
    actual={x.id.split(":")[-1]:x.attributes["projected_handles"] for x in entities if "projected_handles" in x.attributes}
    expected={"21655":(6,7),"23314":(10,11),"23840":(12,13)}
    if name in {"control","unaltered_sides"}:
        expected["22788"]=(8,9)
    assert actual==expected,(name,actual)
print(json.dumps({"blob":blob,"passed":list(cases)}))
