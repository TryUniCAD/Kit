from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Circles.CircleGraph import (
    CircleGraph,
)
from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.Circles.MakeRadialRef import (
    MakeRadialGroup,
)
from convert.adapters.solidworks.Archive.Construction.Circles.MakeRadialVal import (
    MakeRadialVal,
)
from convert.adapters.solidworks.Archive.Construction.Circles.MakeRadialView import (
    MakeRadialView,
)
from convert.adapters.solidworks.Archive.Construction.Dimensions.DimensionGraph import (
    DimensionGraph,
)
from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import (
    FieldInt,
    RequireRecord,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.FeatureTarget import (
    FeatureTarget,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.Origin.MakeOriginFix import (
    MakeOriginFix,
)
from convert.adapters.solidworks.Archive.Construction.PairedRadii.MakeRingArcs import (
    CheckRings,
    MakeRingArcs,
)
from convert.adapters.solidworks.Archive.Construction.PairedRadii.RadiusLabel import (
    RadiusLabel,
)
from convert.adapters.solidworks.Archive.Construction.Profile.BeginProfileMut import (
    BeginProfileMut,
)
from convert.adapters.solidworks.Archive.Construction.Profile.MakeProfileData import (
    MakeProfileData,
)
from convert.adapters.solidworks.Archive.Construction.Profile.ProfileGraph import (
    ProfileGraph,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.RequireDimRows import (
    RequireDimRows,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode


# label order can change without exchanging the two arc slots or their driving lengths
def MakeRingPairMut(
    NameValue: str,
    OwnerValue: ArchiveNode,
    PlaneValue: ArchiveNode,
    Outer: CircleInput,
    Inner: CircleInput,
    Labels: tuple[RadiusLabel, RadiusLabel],
    TargetValue: FeatureTarget,
    Allocator: PersistentIds,
    *,
    DesignIntent: bool,
    InnerFirst: bool = False,
) -> ArchiveNode:
    Graphs, _ = MakeRingSetMut(
        NameValue,
        OwnerValue,
        PlaneValue,
        Outer,
        Inner,
        Labels,
        TargetValue,
        Allocator,
        DesignIntent=DesignIntent,
        InnerFirst=InnerFirst,
    )
    return Graphs[0].ProfileValue


# preserve the concrete local dimensions for the part keywords and the common sketch profile for its first boss
def MakeRingSetMut(
    NameValue: str,
    OwnerValue: ArchiveNode,
    PlaneValue: ArchiveNode,
    Outer: CircleInput,
    Inner: CircleInput,
    Labels: tuple[RadiusLabel, RadiusLabel],
    TargetValue: FeatureTarget,
    Allocator: PersistentIds,
    *,
    DesignIntent: bool,
    InnerFirst: bool = False,
) -> tuple[tuple[ProfileGraph, ...], tuple[DimensionGraph, ...]]:
    AnnotationId = ReadPairIndex(
        OwnerValue, Outer, Inner, Labels, InnerFirst, DesignIntent
    )
    Scratch = PersistentIds(Allocator.NextValue, tuple(Allocator.ReservedSet))
    Profile, Reference, Frame = BeginProfileMut(
        NameValue, OwnerValue, PlaneValue, "z", TargetValue, Scratch
    )
    Curves = MakeRingArcs(Outer, Inner, Profile)
    Sketch = Curves[0].SketchValue
    Profile.FieldsValue.update(MakeProfileData(Sketch, Reference, Frame))
    Graphs = tuple(ProfileGraph(Profile, Curve, Reference, Frame) for Curve in Curves)
    Values = tuple(
        MakeRadialVal(Graph, False, NameValue=Labels[Index].NameValue, ArcIndex=Index)
        for Index, Graph in enumerate(Graphs)
    )
    BindRingDimsMut(Curves, Values, Scratch)
    Dimensions: list[DimensionGraph] = []
    for SlotValue in ((1, 0) if InnerFirst else (0, 1)):
        Graph = Graphs[SlotValue]
        Label = Labels[SlotValue]
        Handle = MakeRadialGroup(Graph, Values, SlotValue)
        Display = MakeRadialView(
            Graph,
            Handle,
            Curves[SlotValue].RadiusValue,
            Label.TextPoint,
            False,
            DesignIntent,
            Label.SelectedLeader,
        )
        Display.FieldsValue.update(
            f58=AnnotationId + len(Dimensions),
            fa38=dict(RequireRecord(Display.FieldsValue["f880"])),
        )
        ValueNode = Values[SlotValue]
        Parameter = ArchiveNode.RequireNode(ValueNode.FieldsValue["f28"])
        Dimensions.append(DimensionGraph(Parameter, ValueNode, Handle, Display))
    Displays = tuple({"o": Entry.DisplayValue} for Entry in Dimensions)
    DisplayList = ArchiveNode.RequireNode(
        RequireRecord(Sketch.FieldsValue["dims"])["f118"]
    )
    DisplayList.FieldsValue.update(items=Displays, n=len(Displays))
    _ = Scratch.NextValue
    Allocator.Allocations.update(Scratch.Allocations)
    Allocator.CounterValue = Scratch.CounterValue
    OwnerValue.FieldsValue["fd44"] = AnnotationId + len(Displays)
    return Graphs, tuple(Dimensions)


# validate both labels and the available display indices before allocating the first sketch identity
def ReadPairIndex(
    OwnerValue: ArchiveNode,
    Outer: CircleInput,
    Inner: CircleInput,
    Labels: tuple[RadiusLabel, ...],
    InnerFirst: bool,
    DesignIntent: bool,
) -> int:
    CheckRings(Outer, Inner)
    if Inner.RadiusValue <= 1e-8:
        raise ValueError("paired radii require active radial placement distances")
    if (
        type(CastValue(object, Labels)) is not tuple
        or len(Labels) != 2
        or any(type(CastValue(object, Entry)) is not RadiusLabel for Entry in Labels)
        or type(CastValue(object, InnerFirst)) is not bool
        or type(CastValue(object, DesignIntent)) is not bool
    ):
        raise TypeError(
            "paired radii require two authored labels and explicit display flags"
        )
    if Labels[0].NameValue.strip().casefold() == Labels[1].NameValue.strip().casefold():
        raise ValueError("paired radii require distinct driving names")
    AnnotationId = FieldInt(OwnerValue.FieldsValue, "fd44")
    if not 0 < AnnotationId <= 0x7FFFFFFD:
        raise ValueError(
            "model annotation counter cannot allocate both radial displays"
        )
    return AnnotationId


# register the fixed point once and each radius against its own arc before attaching displays
def BindRingDimsMut(
    Curves: tuple[CircleGraph, CircleGraph],
    Values: tuple[ArchiveNode, ...],
    Scratch: PersistentIds,
) -> None:
    Sketch = Curves[0].SketchValue
    Fields = RequireDimRows(Sketch)
    Constraint = MakeOriginFix(Sketch, Curves[0].CenterValue)
    Fields.update(
        log_g1=({"d": Constraint.FieldsValue},),
        nlog1=1,
        val_g1=tuple({"d": Value} for Value in Values),
        ng1=len(Values),
    )
    Curves[0].CenterValue.FieldsValue["f20"] = 1
    for Curve, Value in zip(Curves, Values, strict=True):
        Curve.ArcValue.FieldsValue["f20"] = 1
        _ = Scratch.AllocateMut(Value, "f50")
