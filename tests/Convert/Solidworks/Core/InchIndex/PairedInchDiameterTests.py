import json as JsonCodec
from pathlib import Path as FilePath
from struct import pack_into as PackInto

from pytest import mark as TestMark

from convert.adapters.solidworks.Core.Native import KPointLocus
from tests.Convert.Solidworks.Core.InchIndex.DecodeInchCase import DecodeInchCase
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.InchIndex.ScalarFrame import ScalarFrame
from tests.Convert.Solidworks.Core.MarkerFrame import MarkerFrame


# the display and driving cells need independently mutable identities and operands
def DiameterCell(Value: float, Identity: int, RoleCode: int, Index: int) -> bytes:
    CellData = bytearray(ScalarFrame("Width", Value, Identity, RoleCode))
    PackInto("<HHI", CellData, len(CellData) - 16, 0x8102, Index, 4294967295)
    CellData[-8:] = bytes(8)
    return bytes(CellData)


# complete native sketch records exercise the owner and radius and paired operand checks together
@TestMark.parametrize(
    "Scenario",
    ("Valid", "Radius", "Index", "Role", "Gap", "Duplicate", "Label", "Center"),
)
def TestPairedInch(TmpPath: FilePath, Scenario: str) -> None:
    Label = "1.25" if Scenario == "Label" else "1.00"
    Keywords = (
        '<Root><Sketch id="20" Name="Owned">'
        f'<Dimension Name="Width">&lt;MOD-DIAM&gt;{Label}</Dimension>'
        "</Sketch></Root>"
    )
    Radius = 10.0 if Scenario == "Radius" else 12.7
    Center = MarkerFrame(4, (0.0, 0.0))
    EdgeItem = bytearray(MarkerFrame(4, (Radius, 0.0)))
    PackInto("<I", EdgeItem, len(EdgeItem) - 4, 1)
    Circle = bytearray(MarkerFrame(1, Endpoints=(1, 1)) + bytes(20))
    Circle[23:27] = KPointLocus
    PackInto("<H", Circle, 84, 99 if Scenario == "Center" else 0)
    Circle[86:102] = bytes.fromhex("feffffff") * 4
    First = DiameterCell(0.03, 21, 0 if Scenario == "Role" else 1, 0)
    Second = DiameterCell(
        0.0254, 24 if Scenario == "Gap" else 22, 0, 1 if Scenario == "Index" else 0
    )
    Resolved = OwnerFrame("Owned", 20) + Center + EdgeItem + Circle + First + Second
    if Scenario == "Duplicate":
        Resolved += DiameterCell(0.0254, 23, 0, 0)
    Report = JsonCodec.loads(DecodeInchCase(TmpPath, Keywords.encode(), Resolved))
    (Dimension,) = Report["features"][0]["dimensions"]
    if Scenario == "Valid":
        assert Dimension["value_mm"] == 25.4
        assert Dimension["native_offset"] == Report["scalars"][1]["value_offset"]
        assert Dimension["native_role"] == "driving"
    else:
        assert Dimension["value_mm"] is None
        assert Dimension["native_offset"] is None
