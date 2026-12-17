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
def sketch(data):
    model=DecodeNative(archive.streams["swXmlContents/KeyWords"],data,Display=ParseDisplay(archive.get(KInformationStream)))
    return next(s for s in model.sketches if s.object_id==106)

cases={
    "original": [],
    "next_identity": [(85850-4,"i",992)],
    "own_identity": [(85708-4,"i",991)],
    "duplicate": [(85708-4,"i",6)],
    "invalid_identity": [(85708-4,"i",-1)],
    "tag": [(85708+64,"H",0)],
    "jet": [(85708+128,"H",1)],
    "adjacency": [(85708+86,"H",2)],
    "external": [(85708+35,"H",2)],
    "wrong_count": [(85262-14,"i",4)],
    "translated": [(85708+66,"d",.01425)],
}
for name, changes in cases.items():
    probe=bytearray(original)
    for pos, fmt, value in changes:
        struct.pack_into("<"+fmt,probe,pos,value)
    model=sketch(bytes(probe))
    points={e.attributes["point_slot"]:e for e in SketchMarkers(model,set(),{})[0] if "point_slot" in e.attributes}
    if name in {"original","next_identity","own_identity","translated"}:
        item=points[3]
        assert item.kind.value=="point" and item.attributes["local_id"]==(991 if name=="own_identity" else 3),name
        assert item.geometry.point.x==(14.25 if name=="translated" else 10.),name
        assert item.provenance.spans[0].offset==85698 and item.provenance.spans[0].length==142
    else:
        assert 3 not in points,name
print(json.dumps(dict(blob=blob,passed=list(cases))))
