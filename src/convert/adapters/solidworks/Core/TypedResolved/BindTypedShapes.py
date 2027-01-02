from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Native import (
    Constraints,
    KRefSupportSource,
    NativeModel,
    NativeProfile,
    NativeSketch,
)
from convert.adapters.solidworks.Core.TypedResolved.Curves.ReadTypedCurve import (
    ReadTypedCurve,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# a single boss without a line loop still has typed curves relations and a first body
def BindTypedShapes(Model: NativeModel, LinkValue: NativeLink) -> NativeModel:
    (SketchValue,), (Operation,) = Model.sketches, Model.operations
    if Operation.kind != "join" or Operation.profile_id != SketchValue.object_id:
        return Model
    NodesValue = IndexFeatures(LinkValue)
    Profile = RequireNative(NodesValue[SketchValue.object_id], "moProfileFeature_c")
    if (
        ReadExtrude(LinkValue, NodesValue[Operation.object_id], NodesValue).ProfileValue
        is not Profile
    ):
        return Model
    SketchNode = RequireNative(Profile.FieldsValue.get("pd_f80"), "sgSketch")
    Model = BindOutline(Model, SketchNode.FieldsValue)
    (SketchValue,) = Model.sketches
    if (
        not LinkValue.SavedSource
        and SketchNode.FieldsValue.get("nlines") == 2
        and SketchNode.FieldsValue.get("narcs") == 2
    ):
        SketchValue = ReplaceValue(
            PlaceSketch(SketchValue, Model, Profile), HasCapsuleRows=True
        )
    try:
        CurveValue = ReadTypedCurve(SketchNode, LinkValue)
    except (KeyError, TypeError, ValueError):
        BoundSketch = SketchValue
    else:
        BoundSketch = ReplaceValue(
            PlaceSketch(SketchValue, Model, Profile), TypedCurve=CurveValue
        )
    return ReplaceValue(
        Model,
        sketches=(BoundSketch,),
        operations=(ReplaceValue(Operation, creates_base_body=True),),
    )


# the stored plane reference outranks the guess from bytes because a reversed boss keeps the same prefix on every plane
def PlaceSketch(
    SketchValue: NativeSketch, Model: NativeModel, Profile: ArchiveNode
) -> NativeSketch:
    try:
        Reference = RequireNative(Profile.FieldsValue["pd_f78"], "moCompRefPlane_c")
        PlaneId = NativeRecord(Reference.FieldsValue["ff0"])["f00"]
    except (KeyError, TypeError, ValueError):
        return SketchValue
    if type(PlaneId) is not int or not any(
        Plane.object_id == PlaneId for Plane in Model.planes
    ):
        return SketchValue
    return ReplaceValue(
        SketchValue,
        support_plane_id=PlaneId,
        support_source=KRefSupportSource,
        unframed_support_plane_id=None,
    )


# only an inherited sketch without its own bytes takes its outline from the saved line table
def OutlineRect(Fields: Mapping[str, object]) -> tuple[NativeProfile, ...]:
    Points = tuple(
        NativeRecord(NativeRecord(RowValue.get("point")).get("pos"))
        for RowValue in NativeRows(Fields.get("points"))
    )
    Lines = tuple(
        NativeRecord(RowValue.get("line"))
        for RowValue in NativeRows(Fields.get("lines"))
    )
    Slots = tuple(
        (LineValue.get("fc8_s"), LineValue.get("fcc_s")) for LineValue in Lines
    )
    if Slots != ((0, 1), (1, 2), (2, 3), (3, 0)):
        return ()
    Corners = tuple(
        (
            RequireScalar(PointValue.get("x")) / 0.001,
            RequireScalar(PointValue.get("y")) / 0.001,
        )
        for PointValue in Points[:4]
    )
    (LeftEdge, Lower), (Right, Upper) = Corners[0], Corners[2]
    if Corners[1] != (Right, Lower) or Corners[3] != (LeftEdge, Upper):
        return ()
    return (NativeProfile("rectangle", (LeftEdge, Lower, Right, Upper), ()),)


# saved tables decide the outline when the sketch has no marker or only a guessed circle
def BindOutline(Model: NativeModel, Fields: Mapping[str, object]) -> NativeModel:
    (SketchValue,) = Model.sketches
    if Fields.get("arcs") or Fields.get("ellipses"):
        return Model
    Guesses = {
        Profile.parameter_name
        for Profile in SketchValue.profiles
        if Profile.kind == "circle"
    }
    Profiles = (
        tuple(Profile for Profile in SketchValue.profiles if Profile.kind != "circle")
        if SketchValue.markers
        else OutlineRect(Fields)
    )
    if Profiles == SketchValue.profiles:
        return Model
    Dimensions = tuple(
        (
            ReplaceValue(Dimension, kind="length")
            if Dimension.name in Guesses
            else Dimension
        )
        for Dimension in SketchValue.dimensions
    )
    (Owner,) = (
        Feature
        for Feature in Model.features
        if Feature.object_id == SketchValue.object_id
    )
    Rebuilt = ReplaceValue(Owner, dimensions=Dimensions)
    return ReplaceValue(
        Model,
        features=tuple(
            Rebuilt if Feature is Owner else Feature for Feature in Model.features
        ),
        sketches=(
            ReplaceValue(
                SketchValue,
                profiles=Profiles,
                dimensions=Dimensions,
                constraints=Constraints(Rebuilt, SketchValue.markers, Profiles),
            ),
        ),
    )
