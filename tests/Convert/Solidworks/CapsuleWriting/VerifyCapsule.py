from math import isclose as IsClose

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from tests.Convert.Solidworks.SharedOffset.CheckPlaneLink import (
    CheckPlaneLink as VerifyPlaneLink,
)


# the two centres occupy their own slots even though the right arc acquires its identity first
def VerifyPoints(Sketch: ArchiveNode, Document: CadDocument) -> None:
    Lower, Right, Upper, LeftArc = (
        Entity.geometry for Entity in Document.sketches[0].entities
    )
    assert isinstance(Lower, LineGeometry) and isinstance(Upper, LineGeometry)
    assert isinstance(Right, ArcGeometry) and isinstance(LeftArc, ArcGeometry)
    Positions = (
        Lower.start,
        Lower.end,
        Upper.start,
        Upper.end,
        LeftArc.center,
        Right.center,
    )
    Scale = 0.001 if Document.units == UnitSystem.KMillimeter else 1.0
    RowsValue = NativeRows(Sketch.FieldsValue["points"])
    assert len(RowsValue) == 6
    for Index, (Record, Expected) in enumerate(zip(RowsValue, Positions, strict=True)):
        Point = NativeRecord(Record["point"])
        Position = NativeRecord(Point["pos"])
        assert RequireScalar(Position["x"]) == Expected.x * Scale
        assert RequireScalar(Position["y"]) == Expected.y * Scale
        assert Point["f0c"] == (1, 2, 3, 4, 6, 5)[Index]
        if Index < 4:
            assert (Point["fe8"], Point["fec"]) == (2, 0)
            LineRef = RequireNative(Point["h1"], "sgLineHandle")
            ArcRef = RequireNative(Point["h2"], "sgArcHandle")
            assert LineRef.FieldsValue["idx"] == Index // 2
            assert ArcRef.FieldsValue["idx"] == int(Index in (0, 3))
        else:
            assert (Point["fe8"], Point["fec"]) == (1, 1)
            assert Point["h1"] is None and Point["h2"] is None


# shared point slots must close the wire while retaining separate line and arc creation counters
def VerifySegments(Sketch: ArchiveNode) -> None:
    Fields = Sketch.FieldsValue
    Lines = tuple(NativeRecord(Entry["line"]) for Entry in NativeRows(Fields["lines"]))
    ArcRows = tuple(NativeRecord(Entry["arc"]) for Entry in NativeRows(Fields["arcs"]))
    assert len(Lines) == len(ArcRows) == 2
    for Index, Segment in enumerate((*Lines, *ArcRows)):
        assert Segment["f08"] == Index + 1
        assert Segment["f0c"] == Index % 2 + 1
    Boundary = (Lines[0], ArcRows[0], Lines[1], ArcRows[1])
    for Index, Segment in enumerate(Boundary):
        assert Segment["fc8_s"] == Index
        assert Segment["fcc_s"] == (Index + 1) % 4
    for ArcRow, Center in zip(ArcRows, (5, 4), strict=True):
        assert ArcRow["fdc_s"] == Center
        assert ArcRow["fd8"] == 1
    assert Fields["f130"] == Fields["f56c"] == 5
    Counters = NativeRecord(Fields["f140"])
    assert (Counters["f08"], Counters["f0c"], Counters["f10"]) == (7, 3, 3)


# reading the emitted graph must recover the shared support and the driving depth from actual feature references
def VerifyCapsule(Archive: SldprtArchive, Document: CadDocument, Depth: float) -> None:
    Linked = ReadNativeLink(Archive, 0)
    Features = IndexFeatures(Linked)
    Roots = tuple(Features.values())
    Origin, Profile, Extrusion = Roots[-3:]
    assert Origin.ClassValue.NameValue == "moOriginProfileFeature_c"
    assert ReadNativeName(Origin) == "Origin"
    assert ReadNativeName(Profile) == Document.sketches[0].name
    assert ReadNativeName(Extrusion) == Document.feature_timeline[0].name
    PlaneName = Document.support_planes[0].name
    (Plane,) = (
        NodeValue
        for NodeValue in Roots[-6:-3]
        if ReadNativeName(NodeValue) == PlaneName
    )
    OriginRef = Origin.FieldsValue["pd_f78"]
    ProfileRef = Profile.FieldsValue["pd_f78"]
    assert OriginRef is not ProfileRef
    for Reference in (OriginRef, ProfileRef):
        VerifyPlaneLink(
            Reference,
            Linked.ConfigValue.RootValue,
            Plane,
            2 if PlaneName == "Top Plane" else 3,
        )
    assert Origin.FieldsValue["pd_ff0"] == Profile.FieldsValue["pd_ff0"]
    Frame = NativeRecord(Profile.FieldsValue["pd_ff0"])
    assert Frame["has_matrix"] == int(PlaneName == "Top Plane")
    assert (Frame["f58"], Frame["f60"], Frame["f68"]) == (0.0, 0.0, 0.0)
    BossValue = ReadExtrude(Linked, Extrusion, Features)
    assert BossValue.ProfileValue is Profile and not BossValue.IsReversed
    Driver = BossValue.DepthValue.DepthValue
    assert Driver.name == "D1" and Driver.native_value is not None
    assert IsClose(Driver.native_value, Depth, rel_tol=1e-14)
    Sketch = RequireNative(Profile.FieldsValue["pd_f80"], "sgSketch")
    VerifyPoints(Sketch, Document)
    VerifySegments(Sketch)
