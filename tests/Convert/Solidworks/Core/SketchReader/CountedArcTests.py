from struct import pack as PackBytes, pack_into as PackInto

from pytest import mark as TestMark

from convert.adapters.solidworks.Core.Adapter import SketchA
from convert.adapters.solidworks.Core.Native import DecodeNative, KPointLocus
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.InchIndex.ScalarFrame import ScalarFrame
from tests.Convert.Solidworks.Core.MarkerFrame import MarkerFrame


# compact class declarations establish each circular object payload boundary
def ArcClass(Label: bytes) -> bytes:
    return PackBytes("<HHH", 65535, 1, len(Label)) + Label


# nonadjacent marker points distinguish the typed arc from scalar proximity guesses
def ArcStream(Scenario: str) -> bytes:
    Payload = bytearray(
        OwnerFrame("Ring", 20) + PackBytes("<i", 3 if Scenario == "Count" else 4)
    )
    for SlotIndex, Coords in enumerate(((0.004, 0.008), (0.010123, 0.008), (0.0, 0.0))):
        Record = bytearray(MarkerFrame(1) + bytes(40))
        Record[88:92] = bytes(4)
        if not SlotIndex:
            Record[23:27] = KPointLocus
        PackInto("<H", Record, 37, 4)
        PackInto("<d", Record, 48, 1.0)
        PackInto("<Hdd", Record, 64, 30, *Coords)
        PackInto("<i", Record, 92, -2)
        if SlotIndex == 1:
            Record[86:88] = ArcClass(b"sgArcHandle") + PackBytes("<Hii", 0, -1, 0)
        Payload.extend(PackBytes("<Hii", 0, 0, SlotIndex + 1) + Record)
    Payload.extend(PackBytes("<Hii", 1, 0, 4) + MarkerFrame(0) + bytes(277))
    Payload.extend(PackBytes("<4iHii", 0, 0, 0, 1, 0, 0, 1))
    ArcValue = bytearray(MarkerFrame(1)[:64])
    ArcValue[23:27] = KPointLocus
    PackInto("<H", ArcValue, 37, 4)
    PackInto("<d", ArcValue, 48, 1.0)
    Payload.extend(
        ArcValue
        + PackBytes(
            "<4HdiH4i",
            1,
            1,
            1,
            0,
            -1.0,
            1,
            1 if Scenario == "Center" else 0,
            -2,
            -2,
            -2,
            -2,
        )
    )
    Payload.extend(
        bytes(32)
        + PackBytes("<H", 1)
        + ArcClass(b"sgCircleDim")
        + PackBytes("<iH", 0, 0x8090)
    )
    Payload.extend(
        ScalarFrame("Width", 0.012 if Scenario == "Measurement" else 0.012246, 37, 0)[
            :-51
        ]
    )
    Payload.extend(
        bytes(3)
        + PackBytes("<4i", 37, 0, 0, 0)
        + bytes(5)
        + PackBytes("<i4H", 15, 2, 0, 0, 0)
    )
    Payload.extend(
        PackBytes(
            "<HHii",
            0x8101 if Scenario == "Class" else 0x8100,
            1 if Scenario == "Slot" else 0,
            -1,
            0,
        )
    )
    Payload.extend(
        ArcClass(b"sgEntHandle")
        + PackBytes("<Hiii", 0x777F, -2, -1, 0)
        + PackBytes("<2i3d", 0, 0, 1.0, 0.0, 0.0)
    )
    Payload.extend(
        PackBytes("<7Hi", 0x8051, 1, 0x8091, 0x8051, 1, 0x8100, 0, -1)
        + bytes(34)
        + PackBytes("<ii", 1, 1)
    )
    if Scenario == "Duplicate":
        Payload.extend(ScalarFrame("Width", 0.012246, 38, 0))
    return bytes(Payload)


# the projected circle must retain its original diameter parameter across unit displays
@TestMark.parametrize(
    "Scenario",
    ("Metric", "Inch", "Count", "Measurement", "Slot", "Class", "Center", "Duplicate"),
)
def TestCountedArc(Scenario: str) -> None:
    Label = "0.48" if Scenario == "Inch" else "12.25"
    Keywords = f'<Root><Sketch id="20" Name="Ring"><Dimension Name="Width">&lt;MOD-DIAM&gt;{Label}</Dimension></Sketch></Root>'
    Model = DecodeNative(
        Keywords.encode(),
        ArcStream(Scenario),
        Display=LinearDisplay("in" if Scenario == "Inch" else "mm", 2),
    )
    (Native,) = Model.sketches
    if Scenario not in ("Metric", "Inch"):
        assert not any(Profile.CheckedArc for Profile in Native.profiles)
        return
    (Profile,) = Native.profiles
    assert Profile.CheckedArc
    Sketch = SketchA(Native, {"sldprt:parameter:20:Width"})
    (Relation,) = [Entry for Entry in Sketch.constraints if Entry.kind == "diameter"]
    assert Relation.parameter_id == "sldprt:parameter:20:Width"
    assert Relation.references[0].entity_id == Sketch.closed_profile_entity_ids[0][0]
    assert abs(Profile.coordinates[2] - 6.123) < 1e-10
