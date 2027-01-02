from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadAnnTargets import ReadAnnTargets
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Sketch import SketchEntity
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.Core.PairedRadii.PairSource import KInner, KLabels, KOuter


# two endpoint uses must select the same seam while both centres resolve to the fixed point
def AssertRingArcs(Sketch: ArchiveNode) -> tuple[ArchiveNode, ...]:
    Fields = Sketch.FieldsValue
    Points = tuple(
        NativeRecord(Entry["point"]) for Entry in NativeRows(Fields["points"])
    )
    Curves = tuple(NativeRecord(Entry["arc"]) for Entry in NativeRows(Fields["arcs"]))
    assert Fields["npoints"] == len(Points) == 3 and Fields["narcs"] == len(Curves) == 2
    assert tuple(Point["f0c"] for Point in Points) == (2, 1, 3)
    Center = Points[0]
    assert Center["h1"] is None and Center["h2"] is None
    assert (Center["f20"], Center["fe8"], Center["fec"]) == (1, 2, 2)
    assert Center["pos"] == {"x": KOuter.CenterValue[0], "y": KOuter.CenterValue[1]}
    (Fixed,) = NativeRows(NativeRecord(Fields["dims"])["log_g1"])
    Relation = NativeRecord(Fixed["d"])
    assert Relation["f80"] == 17
    assert RequireNative(Relation["h1"], "sgPointHandle").FieldsValue["idx"] == 0
    Handles: list[ArchiveNode] = []
    for Index, Circle in enumerate((KOuter, KInner)):
        Marker, Curve = Points[Index + 1], Curves[Index]
        assert Marker["pos"] == {"x": Circle.MarkerValue[0], "y": Circle.MarkerValue[1]}
        assert (Marker["fe4"], Marker["fe8"], Marker["fec"]) == (2, 2, 0)
        assert Marker["h2"] is None
        Handle = RequireNative(Marker["h1"], "sgArcHandle")
        assert Handle.FieldsValue["idx"] == Index
        Handles.append(Handle)
        assert Curve["f08"] == Curve["f0c"] == Index + 1
        assert Curve["fc8_s"] == Curve["fcc_s"] == Index + 1
        assert Curve["fdc_s"] == 0 and Curve["fd8"] == 1
    return tuple(Handles)


# each display must return to the same sketch and the right value even after a display reorder
def AssertPairViews(Sketch: ArchiveNode, InnerFirst: bool, FirstLabel: int) -> None:
    Dimensions = NativeRecord(Sketch.FieldsValue["dims"])
    Items = RequireNative(Dimensions["f118"], "suObList")
    Displays = NativeRows(Items.FieldsValue["items"])
    Order = (1, 0) if InnerFirst else (0, 1)
    for Offset, (Entry, Index) in enumerate(zip(Displays, Order, strict=True)):
        Fields = RequireNative(Entry["o"], "moDisplayRadialDim_c").FieldsValue
        (LinkRow,) = NativeRows(Fields["f850"])
        Handle = RequireNative(LinkRow["o"], "moSkDimHandleRadial_c").FieldsValue
        assert Handle["ff0"] is Sketch and Handle["ff8"] == Index
        Label = KLabels[Index]
        assert Fields["f58"] == FirstLabel + Offset
        assert Fields["fa38"] == Fields["f880"]
        assert Fields["ff80"] == Label.SelectedLeader
        assert Fields["f950"] == (KOuter, KInner)[Index].RadiusValue
        TextValue = NativeRecord(Fields["f6a0"])
        assert TextValue["f10"] == 20
        assert TextValue["f38"] == {
            "x": Label.TextPoint[0],
            "y": Label.TextPoint[1],
            "z": 0.0,
        }


# the existing annular reader must bind the actual drivers independently of the display order
def AssertPair(
    Sketch: ArchiveNode, Owners: tuple[int, int], InnerFirst: bool, FirstLabel: int
) -> None:
    Handles = AssertRingArcs(Sketch)
    AssertPairViews(Sketch, InnerFirst, FirstLabel)
    Center = PlaneVector(*(Value * 1000 for Value in KOuter.CenterValue))
    Circles = tuple(
        SketchEntity(
            id=f"arc:{Index}",
            kind=GeometryKind.KCircle,
            geometry=CircleGeometry(Center, Circle.RadiusValue * 1000),
            attributes=FreezeMapping({"object_index": Index}),
        )
        for Index, Circle in enumerate((KOuter, KInner), start=1)
    )
    Targets = ReadAnnTargets(Sketch, Circles)
    Values = NativeRows(NativeRecord(Sketch.FieldsValue["dims"])["val_g1"])
    assert KOuter.MarkerValue[0] - KOuter.CenterValue[0] != KOuter.RadiusValue
    for Index, Label in enumerate(KLabels):
        Dimension, Parameter, Entity = Targets[Label.NameValue]
        assert Values[Index]["d"] is Dimension and Entity is Circles[Index]
        assert Dimension.FieldsValue["f50"] == Owners[Index]
        assert Parameter.FieldsValue["f58"] == (KOuter, KInner)[Index].RadiusValue
        Active = RequireNative(Dimension.FieldsValue["h1"], "sgArcHandle")
        assert Active.FieldsValue["idx"] == Index and Active not in Handles
