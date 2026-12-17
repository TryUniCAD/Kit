"""Run from the repository root against the recorded research blob."""
import pathlib, subprocess, sys, struct, json

sys.path.insert(0, str(pathlib.Path("src").resolve()))
from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core.Native import DecodeNative
from convert.adapters.solidworks.Core.Adapter import ParseDisplay, KInformationStream

blob = "d653052b646bc670367ca9998a0508bab8b7c17a"
raw = subprocess.check_output(["git", "cat-file", "blob", blob])
arc = SldprtArchive.from_bytes(raw)
data = arc.streams["Contents/Config-0-ResolvedFeatures"]
expected = {"D1": (14,11), "D2": (16,11)}
swap = [(i,5) for i in (19563,19704)] + [(i,3) for i in (19986,20127)]
unequal = [(i+66,-.00125) for i in (16569,16893)] + [(i+66,.00130) for i in (16731,17055)]
cases = {
    "original": [], "exchange": swap,
    "unequal": unequal + [(19659,.00125),(20082,.00130)],
    "wrong side": unequal + [(19659,.00130),(20082,.00125)],
    "display": [(19563,5)], "driver": [(20127,3)],
    "duplicate": swap[:2], "count": [(17491,5)],
    "datum": [(17532,1)], "kind": [(19702,0x8101)],
    "common": [(19575,1),(19716,1)], "rounded": [(19659,.00125)],
}
for name, changes in cases.items():
    probe = bytearray(data)
    for offset, value in changes:
        struct.pack_into("<d" if isinstance(value,float) else "<H",probe,offset,value)
    model = DecodeNative(arc.streams["swXmlContents/KeyWords"],bytes(probe),Display=ParseDisplay(arc.get(KInformationStream)))
    dims = model.sketches[1].dimensions
    assert len(dims)==2
    if name in ("original","exchange","unequal"):
        refs = expected if name!="exchange" else {"D1":(16,11),"D2":(14,11)}
        assert {d.name:d.SegmentIndices for d in dims} == refs, name
        assert {d.name:d.value_mm for d in dims} == ({"D1":1.25,"D2":1.30} if name=="unequal" else {"D1":1.27,"D2":1.27}),name
    else:
        assert all(d.SegmentIndices is None and d.native_offset is None for d in dims), name
print(json.dumps({"blob":blob,"passed":list(cases)}))
