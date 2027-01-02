from dataclasses import replace as Replace
from io import BytesIO
from math import tau as FullTurn

from pytest import mark as MarkTests

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.CapsuleGraph import (
    CapsuleGraph,
)
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.Capsules.PrepareCapsule import (
    PrepareCapsule,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.geometry.Models.GeometryCurves import ArcGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import (
    CapsuleEdges,
    KCapsuleInputs,
    MakeCapsuleDoc,
)
from tests.Convert.Solidworks.CapsuleWriting.VerifyCapsule import VerifyCapsule


# independently selected compressors must preserve every logical stream without publishing a candidate
def PrepareProfile(Document: CadDocument, Quick: bool) -> tuple[bytes, SldprtArchive]:
    Target = BytesIO(b"existing")
    Encoder = "solidworks_quick_deflate" if Quick else "solidworks_classic_deflate"
    Locator = "C:\\Kit\\Capsules\\" + str(Document.metadata["name"]) + ".SLDPRT"
    Options = WriteOptions(values={"final_destination": Locator, Encoder: True})
    Prepared = PrepareCapsule(Document, Target, 1794700000, Options)
    assert Target.getvalue() == b"existing"
    Geometry = Prepared.ProfileValue.GeometryValue
    assert isinstance(Geometry, CapsuleGraph)
    Boundary = Geometry.BoundaryValue
    assert len(Boundary) == 4
    for Index, Segment in enumerate(Boundary):
        Following = Boundary[(Index + 1) % len(Boundary)]
        assert Segment.FieldsValue["_end"] is Following.FieldsValue["_start"]
    Archive = SldprtArchive.from_bytes(Prepared.BytesValue)
    assert len(Archive.streams) == 10
    assert Archive.streams == Prepared.StreamsValue
    return Prepared.BytesValue, Archive


# the disclosed independent depth edits must retain each support and every rotated join in both unit systems
@MarkTests.parametrize(("Support", "Factor"), (("Front", 1.23), ("Top", 0.87)))
@MarkTests.parametrize("UnitsValue", (UnitSystem.KMeter, UnitSystem.KMillimeter))
def TestCapsuleBoss(Support: str, Factor: float, UnitsValue: UnitSystem) -> None:
    Initial = KCapsuleInputs[Support][-1]
    for Depth in (Initial, Initial * Factor):
        Source = MakeCapsuleDoc(Support, Depth, UnitsValue).to_json()
        Document = CadDocument.from_json(Source)
        Classic, Archive = PrepareProfile(Document, False)
        Quick, Alternate = PrepareProfile(Document, True)
        assert Document.to_json() == Source
        assert Classic != Quick
        assert Archive.streams == Alternate.streams
        VerifyCapsule(Archive, Document, Depth)


# native coordinates must preserve small joins after the sketch moves far from the origin
@MarkTests.parametrize("Angle", (0.0, 0.317))
def TestFarJoins(Angle: float) -> None:
    Source = MakeCapsuleDoc("Front")
    Edges = CapsuleEdges(PlaneVector(0.05, 1.0), 0.001, 0.1, Angle)
    Profile = Replace(Source.sketches[0], entities=Edges)
    Document = Replace(Source, sketches=(Profile,))
    _, Archive = PrepareProfile(Document, False)
    VerifyCapsule(Archive, Document, KCapsuleInputs["Front"][-1])


# a short translated centre line can round away a slope retained by the longer diameter
@MarkTests.parametrize("Angle", (1e-12, -1e-12, 3.5e-14))
def TestShortCap(Angle: float) -> None:
    Source = MakeCapsuleDoc("Front")
    Edges = CapsuleEdges(PlaneVector(0.0, 1.0), 0.02, 0.0001, Angle)
    Profile = Replace(Source.sketches[0], entities=Edges)
    Document = Replace(Source, sketches=(Profile,))
    _, Archive = PrepareProfile(Document, False)
    VerifyCapsule(Archive, Document, KCapsuleInputs["Front"][-1])


# translating either positive sweep by a whole turn must preserve the identical native boundary
@MarkTests.parametrize(("Index", "Shift"), ((1, FullTurn), (3, -FullTurn)))
def TestArcTurn(Index: int, Shift: float) -> None:
    Source = MakeCapsuleDoc("Front")
    Edges = CapsuleEdges(PlaneVector(0.0, 0.0), 0.005, 0.03, 0.0)
    Profile = Replace(Source.sketches[0], entities=Edges)
    Baseline = Replace(Source, sketches=(Profile,))
    Curve = Edges[Index].geometry
    assert isinstance(Curve, ArcGeometry)
    Moved = Replace(
        Curve,
        start_angle=Curve.start_angle + Shift,
        end_angle=Curve.end_angle + Shift,
    )
    Changed = list(Edges)
    Changed[Index] = Replace(Edges[Index], geometry=Moved)
    NewProfile = Replace(Profile, entities=tuple(Changed))
    Document = Replace(Source, sketches=(NewProfile,))
    Original, _ = PrepareProfile(Baseline, False)
    Prepared, Archive = PrepareProfile(Document, False)
    assert Original == Prepared
    VerifyCapsule(Archive, Document, KCapsuleInputs["Front"][-1])
