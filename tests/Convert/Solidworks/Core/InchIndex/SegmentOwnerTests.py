import json as JsonCodec
from pathlib import Path as FilePath
from struct import pack_into as PackInto

from pytest import mark as TestMark

from convert.adapters.solidworks.Core.Native import KPointLocus
from tests.Convert.Solidworks.Core.InchIndex.DecodeInchCase import DecodeInchCase
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.InchIndex.ScalarFrame import ScalarFrame
from tests.Convert.Solidworks.Core.MarkerFrame import MarkerFrame


# two distances round to one label so only segment references and coordinates can distinguish them
@TestMark.parametrize(
    "Scenario", ("Measured", "Count", "Duplicate", "Reversed", "Datum")
)
def TestSegments(TmpPath: FilePath, Scenario: str) -> None:
    Keywords = b'<Root><Sketch id="20" Name="Owned"><Dimension Name="A">0.05</Dimension><Dimension Name="B">0.05</Dimension></Sketch></Root>'
    Stream = bytearray(OwnerFrame("Owned", 20))
    for Point in (
        (0.0, 8.0),
        (0.0, -8.0),
        (-1.25, 4.0),
        (1.3, -4.0),
        (-1.25, -4.0),
        (1.3, 4.0),
    ):
        Stream.extend(MarkerFrame(4, Point))
    PackInto("<I", Stream, len(Stream) - 14, 4 if Scenario == "Count" else 5)
    for Index, SegmentEnds in enumerate(((0, 1), (2, 5), (2, 4), (4, 3), (5, 3))):
        RowItem = bytearray(MarkerFrame((4, 1, 2, 1, 2)[Index], Endpoints=SegmentEnds))
        RowItem[23:27] = KPointLocus
        if Index == 0 and Scenario != "Datum":
            PackInto("<H", RowItem, 27, 2)
        Stream.extend(RowItem)
    Stream.extend(MarkerFrame(1))
    for NameValue, Identity, Value, EdgeItem in (
        ("A", 21, 0.00125, 2),
        ("B", 23, 0.00130, 4),
    ):
        for StepItem in (0, 1):
            CellData = bytearray(
                ScalarFrame(NameValue, Value, Identity + StepItem, 1 - StepItem)
            )
            Target = (
                2
                if Scenario == "Duplicate"
                else 6 - EdgeItem if Scenario == "Reversed" else EdgeItem
            )
            PackInto(
                "<HHIHHI",
                CellData,
                len(CellData) - 16,
                0x8102,
                Target,
                4294967295,
                0x8102,
                0,
                4294967295,
            )
            Stream.extend(CellData)
    Report = JsonCodec.loads(DecodeInchCase(TmpPath, Keywords, bytes(Stream)))
    Dimensions = Report["features"][0]["dimensions"]
    assert len(Dimensions) == 2
    if Scenario == "Measured":
        assert {
            EntryValue["name"]: EntryValue["SegmentIndices"]
            for EntryValue in Dimensions
        } == {
            "A": [8, 6],
            "B": [10, 6],
        }
    else:
        assert all(EntryValue["native_offset"] is None for EntryValue in Dimensions)
