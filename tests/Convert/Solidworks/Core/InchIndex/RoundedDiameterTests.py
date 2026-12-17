import json as JsonCodec
from pathlib import Path as FilePath

from tests.Convert.Solidworks.Core.InchIndex.DecodeInchCase import DecodeInchCase
from tests.Convert.Solidworks.Core.InchIndex.OwnerFrame import OwnerFrame
from tests.Convert.Solidworks.Core.InchIndex.ScalarFrame import ScalarFrame


# a complete native feature stream distinguishes display precision from scalar ownership
def TestRoundedDiameter(TmpPath: FilePath) -> None:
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
    Labels = {Case[0]: Case[1] for Case in Cases}
    Dimensions = "".join(
        f'<Dimension Name="{Name}">&lt;MOD-DIAM&gt;{Text}</Dimension>'
        for Name, Text in Labels.items()
    )
    Keywords = f'<Root><Feature id="20" Name="Owned" Type="Datum">{Dimensions}</Feature></Root>'
    Resolved = OwnerFrame("Owned", 20) + b"".join(
        ScalarFrame(Case[0], Case[2], Case[3], Case[4])[:-8] + bytes(8)
        for Case in Cases
    )
    Report = JsonCodec.loads(
        DecodeInchCase(TmpPath, Keywords.encode(), Resolved, "mm")
    )
    Rows = {Row["name"]: Row for Row in Report["features"][0]["dimensions"]}
    assert set(Rows) == set(Labels)
    for Name in ("Rounded", "Boundary"):
        Scalar = next(Item for Item in Report["scalars"] if Item["name"] == Name)
        assert Rows[Name]["native_offset"] == Scalar["value_offset"]
        assert Rows[Name]["value_mm"] == Scalar["value"] * 1000
        assert Rows[Name]["operands"] == Scalar["operands"]
    for Name in ("Outside", "Duplicate", "Missing", "Display", "Excess"):
        assert Rows[Name]["native_offset"] is None
