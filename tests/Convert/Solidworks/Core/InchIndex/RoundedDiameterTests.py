import json as JsonCodec
from pathlib import Path as FilePath
from struct import pack as PackBytes

from tests.Convert.Solidworks.Core.InchIndex.DecodeInchCase import DecodeInchCase
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.InchIndex.ScalarFrame import ScalarFrame


# a complete native feature stream distinguishes display precision from scalar ownership
def TestRoundInch(TmpPath: FilePath) -> None:
    Cases = (
        ("Rounded", "18.35", 0.018354, 10, 0),
        ("Boundary", "16.80", 0.016794999999999994, 11, 0),
        ("Outside", "18.35", 0.018356, 12, 0),
        ("Duplicate", "18.35", 0.018353, 13, 0),
        ("Duplicate", "18.35", 0.018351, 14, 0),
        ("Missing", "18.35", 0.018354, None, 0),
        ("Display", "18.35", 0.018354, 15, 1),
        ("Excess", "18.354", 0.0183541, 16, 0),
    )
    Labels = {CaseEntry[0]: CaseEntry[1] for CaseEntry in Cases}
    Dimensions = "".join(
        f'<Dimension Name="{NameValue}">&lt;MOD-DIAM&gt;{LabelText}</Dimension>'
        for NameValue, LabelText in Labels.items()
    )
    Keywords = f'<Root><Feature id="20" Name="Owned" Type="Datum">{Dimensions}</Feature></Root>'
    Resolved = OwnerFrame("Owned", 20) + b"".join(
        ScalarFrame(CaseEntry[0], CaseEntry[2], CaseEntry[3], CaseEntry[4])[:-8]
        + bytes(8)
        for CaseEntry in Cases
    )
    Report = JsonCodec.loads(DecodeInchCase(TmpPath, Keywords.encode(), Resolved, "mm"))
    RowItems = {
        RowItem["name"]: RowItem for RowItem in Report["features"][0]["dimensions"]
    }
    assert set(RowItems) == set(Labels)
    for NameValue in ("Rounded", "Boundary"):
        Scalar = next(
            EntryValue
            for EntryValue in Report["scalars"]
            if EntryValue["name"] == NameValue
        )
        assert RowItems[NameValue]["native_offset"] == Scalar["value_offset"]
        assert RowItems[NameValue]["value_mm"] == Scalar["value"] * 1000
        assert RowItems[NameValue]["operands"] == Scalar["operands"]
    for NameValue in ("Outside", "Duplicate", "Missing", "Display", "Excess"):
        assert RowItems[NameValue]["native_offset"] is None


# a matching display value in an anonymous cell cannot identify a dimension in the same feature
def TestCellOwner(TmpPath: FilePath) -> None:
    Keywords = (
        b'<Root><Feature id="20" Name="Owned" Type="Datum">'
        b'<Dimension Name="Length">10.00</Dimension>'
        b'<Dimension Name="Radius">R13.42</Dimension></Feature></Root>'
    )
    Resolved = (
        OwnerFrame("Owned", 20)
        + ScalarFrame("Radius", 0.0134162, 12, 0)
        + PackBytes("<IdIIIId", 4294967295, 0.010004, 8, 16, 1, 1, 0.010004)
    )
    Report = JsonCodec.loads(DecodeInchCase(TmpPath, Keywords, Resolved, "mm"))
    Length, Radius = Report["features"][0]["dimensions"]
    assert Length["value_mm"] == 10.0
    assert Length["native_offset"] is None
    assert Length["native_value"] is None
    assert Radius["value_mm"] == 13.4162
    assert Radius["native_offset"] == Report["scalars"][0]["value_offset"]
