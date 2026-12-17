from struct import pack as PackBytes, pack_into as PackInto

from pytest import mark as TestMark

from convert.adapters.solidworks.Core.Adapter import SketchA
from convert.adapters.solidworks.Core.Native import DecodeNative, KPointLocus
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.InchIndex.ScalarFrame import ScalarFrame
from tests.Convert.Solidworks.Core.MarkerFrame import MarkerFrame


# compact class declarations establish each circular object's payload boundary
def ArcClass(Name: bytes) -> bytes:
    return PackBytes("<HHH", 65535, 1, len(Name)) + Name


# nonadjacent marker points distinguish the typed arc from scalar proximity guesses
def ArcStream(Case: str) -> bytes:
    Data = bytearray(
        OwnerFrame("Ring", 20) + PackBytes("<i", 3 if Case == "Count" else 4)
    )
    for Slot, Coords in enumerate(((0.004, 0.008), (0.010123, 0.008), (0.0, 0.0))):
        Row = bytearray(MarkerFrame(1) + bytes(40))
        Row[88:92] = bytes(4)
        if not Slot:
            Row[23:27] = KPointLocus
        PackInto("<H", Row, 37, 4)
        PackInto("<d", Row, 48, 1.0)
        PackInto("<Hdd", Row, 64, 30, *Coords)
        PackInto("<i", Row, 92, -2)
        if Slot == 1:
            Row[86:88] = ArcClass(b"sgArcHandle") + PackBytes("<Hii", 0, -1, 0)
        Data.extend(PackBytes("<Hii", 0, 0, Slot + 1) + Row)
    Data.extend(PackBytes("<Hii", 1, 0, 4) + MarkerFrame(0) + bytes(277))
    Data.extend(PackBytes("<4iHii", 0, 0, 0, 1, 0, 0, 1))
    Arc = bytearray(MarkerFrame(1)[:64])
    Arc[23:27] = KPointLocus
    PackInto("<H", Arc, 37, 4)
    PackInto("<d", Arc, 48, 1.0)
    Data.extend(
        Arc
        + PackBytes(
            "<4HdiH4i",
            1,
            1,
            1,
            0,
            -1.0,
            1,
            1 if Case == "Center" else 0,
            -2,
            -2,
            -2,
            -2,
        )
    )
    Data.extend(
        bytes(32)
        + PackBytes("<H", 1)
        + ArcClass(b"sgCircleDim")
        + PackBytes("<iH", 0, 0x8090)
    )
    Data.extend(
        ScalarFrame("Width", 0.012 if Case == "Measurement" else 0.012246, 37, 0)[:-51]
    )
    Data.extend(
        bytes(3)
        + PackBytes("<4i", 37, 0, 0, 0)
        + bytes(5)
        + PackBytes("<i4H", 15, 2, 0, 0, 0)
    )
    Data.extend(
        PackBytes(
            "<HHii",
            0x8101 if Case == "Class" else 0x8100,
            1 if Case == "Slot" else 0,
            -1,
            0,
        )
    )
    Data.extend(
        ArcClass(b"sgEntHandle")
        + PackBytes("<Hiii", 0x777F, -2, -1, 0)
        + PackBytes("<2i3d", 0, 0, 1.0, 0.0, 0.0)
    )
    Data.extend(
        PackBytes("<7Hi", 0x8051, 1, 0x8091, 0x8051, 1, 0x8100, 0, -1)
        + bytes(34)
        + PackBytes("<ii", 1, 1)
    )
    if Case == "Duplicate":
        Data.extend(ScalarFrame("Width", 0.012246, 38, 0))
    return bytes(Data)


# the projected circle must retain its original diameter parameter across unit displays
@TestMark.parametrize(
    "Case",
    ("Metric", "Inch", "Count", "Measurement", "Slot", "Class", "Center", "Duplicate"),
)
def TestCountedArc(Case: str) -> None:
    Label = "0.48" if Case == "Inch" else "12.25"
    Keywords = f'<Root><Sketch id="20" Name="Ring"><Dimension Name="Width">&lt;MOD-DIAM&gt;{Label}</Dimension></Sketch></Root>'
    Model = DecodeNative(
        Keywords.encode(),
        ArcStream(Case),
        Display=LinearDisplay("in" if Case == "Inch" else "mm", 2),
    )
    (Native,) = Model.sketches
    if Case not in ("Metric", "Inch"):
        assert not any(Profile.CheckedArc for Profile in Native.profiles)
        return
    (Profile,) = Native.profiles
    assert Profile.CheckedArc
    Sketch = SketchA(Native, {"sldprt:parameter:20:Width"})
    (Rule,) = [Item for Item in Sketch.constraints if Item.kind == "diameter"]
    assert Rule.parameter_id == "sldprt:parameter:20:Width"
    assert Rule.references[0].entity_id == Sketch.closed_profile_entity_ids[0][0]
    assert abs(Profile.coordinates[2] - 6.123) < 1e-10
