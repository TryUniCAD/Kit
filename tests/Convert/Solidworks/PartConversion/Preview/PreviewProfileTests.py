from dataclasses import replace as ReplaceValue
from math import dist as Distance
from typing import cast as CastValue

from pytest import approx as Approx, mark as MarkTests

from convert import open_document as OpenDocument
from convert.api.EditPartSizes import EditPartSizes
from convert.api.SetChamferPair import SetChamferPair
from convert.api.SetDepthLink import SetDepthLink
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Core.SolidworksLocalBodyTests import ShellMeasures
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import KMeasuredChmfs
from tests.Convert.Solidworks.PartConversion.BlockSolids.AssertBlock import AssertBlock
from tests.Convert.Solidworks.PartConversion.BlockSolids.MakeBlockInput import (
    MakeBlockInput,
)
from tests.Convert.Solidworks.PartConversion.ConicSolids.MakeSolidInput import (
    MakeSolidInput,
)
from tests.Convert.Solidworks.PartConversion.Preview.ReadPreview import (
    ReadEditable,
    ReadPreview,
)
from tests.Convert.Solidworks.PartConversion.PrismSurface.MakePrismInput import (
    MakePrismInput,
)
from tests.Convert.Solidworks.PlainWriting.ColdChamfer.MakeBevelCase import (
    MakeBevelCase,
)
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ConicProfile.ChangeProfile import (
    ChangeProfile,
)
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ConicProfile.MakeConicCase import (
    MakeConicCase,
)
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasuredCases


# the pinned area grows only along the perimeter while the signed volume follows the edited depth
@MarkTests.parametrize(("RoleName", "Quick"), (("Skew", False), ("Step", True)))
def TestPrismEdit(RoleName: str, Quick: bool) -> None:
    Payload, Options, Initial = MakePrismInput(RoleName, Quick)
    Document = ReadEditable(Payload, Options)
    (Driver,) = Document.parameters
    _, Corners, Depth = KMeasuredCases[RoleName]
    Perimeter = sum(
        Distance(Point, Corners[Index - 1]) for Index, Point in enumerate(Corners)
    )
    BaseArea = CastValue(float, Initial["area_m2"]) * 1e6
    BaseVolume = CastValue(float, Initial["volume_m3"]) * 1e9
    First, Second, _ = CastValue(list[float], Initial["centre_of_mass_m"])
    Length = Depth * 1.5
    Edited = EditPartSizes(Document, {Driver.id: Length})
    for Stage, Height in ((Document, Depth), (Edited, Length)):
        Preview = ReadPreview(Stage)
        (Solid,) = Preview.Bodies
        Volume, AreaValue, Center = ShellMeasures(Preview.Model)
        assert Volume == Approx(BaseVolume * Height / Depth, rel=1e-10)
        assert AreaValue == Approx(BaseArea + Perimeter * (Height - Depth), rel=1e-10)
        assert Center == Approx((First * 1000, Second * 1000, Height / 2), abs=1e-9)
        assert Solid.topology.volume == Approx(Volume, rel=1e-10)
        assert Solid.topology.surface_area == Approx(AreaValue, rel=1e-10)
        assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(
            Center, abs=1e-9
        )


# enabling the equation must resize the independent boss when the sketch width changes
def TestLinkedDepth() -> None:
    Payload, _, Options = MakeBlockInput(False, 1)
    Linked = SetDepthLink(ReadEditable(Payload, Options), True)
    WidthId, HeightId = Linked.sketches[0].parameter_ids
    Width, Height = 47.875, 16.25
    Depth = Width / 2
    Edited = EditPartSizes(Linked, {WidthId: Width, HeightId: Height})
    Preview = ReadPreview(Edited)
    AssertBlock(
        ReplaceValue(Edited, brep=Preview.Model, bodies=Preview.Bodies),
        (0.0, 0.0, 0.0),
        (Width, Height, Depth),
        Width * Height * Depth,
        2 * (Width * Height + Width * Depth + Height * Depth),
        (Width / 2, Height / 2, Depth / 2),
    )


# an independent cold read of the second pinned file supplies both geometry and physical measurements
def CompareTarget(Edited: CadDocument, Payload: bytes) -> None:
    Expected = OpenDocument(Payload, source_format="solidworks.sldprt")
    assert Expected.source.sha256 != Edited.source.sha256
    Preview = ReadPreview(CadDocument.from_json(Edited.to_json()))
    assert Preview.Model == Expected.brep
    (Solid,) = Preview.Bodies
    (Target,) = Expected.bodies
    assert Solid.topology == Target.topology
    assert (
        Solid.attributes["solidworks.body_centroid_mm"]
        == Target.attributes["solidworks.body_centroid_mm"]
    )


# profile edits alter the sketch centre and radial convention or axes independently of boss depth
@MarkTests.parametrize("Ellipse", (False, True))
def TestConicEdit(Ellipse: bool) -> None:
    Document, _ = MakeConicCase(Ellipse, False)
    Payload, _, Options = MakeSolidInput(Ellipse, 1)
    Edited = ChangeProfile(Document, ReadEditable(Payload, Options))
    CompareTarget(Edited, Payload)


# switching the reference face moves the larger setback to the other side of the clipped corner
def TestBevelEdit() -> None:
    Document, _ = MakeBevelCase(KMeasuredChmfs[0])
    Payload, _, _ = MakeBlockInput(True, 1)
    Edited = SetChamferPair(Document, KMeasuredChmfs[1].SetbacksValue[1], True)
    CompareTarget(Edited, Payload)
