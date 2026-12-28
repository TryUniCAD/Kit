from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
    SameNumbers,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    NumberValue,
    ObjectFields,
    PointCoords,
    SeriesItems,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Rectangle.OrderLines import OrderLines
from convert.adapters.Fusion.Native.Rectangle.ReadRectRules import ReadRectAnchor
from convert.adapters.Fusion.Native.Rectangle.ReadRectUnits import ReadRectUnits
from convert.adapters.Fusion.Native.Rectangle.ReadRectangle import ReadRectangle
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.Enums.EnumGeometry import ConstraintKind
from interchange.geometry.Models.Sketch import ConstraintRef, SketchRelation


# the api seed keeps its one coincidence and two dimensions without inventing four missing axis constraints
def ReadMoveSketch(
    Graph: NativeGraph, Context: ExtrudeContext, FeatureName: str = "Move"
) -> tuple[RectSketchProof, RectGeometry]:
    Rules = LinkedNodes(Graph, Context.Sketch, "constraints")
    Dimensions = LinkedNodes(Graph, Context.Sketch, "dimensions")
    SameNodes(Rules, Graph.ByClass("SketchGeomConstraint"))
    SameNodes(Dimensions, Graph.ByClass("FusionSketchLinearDim"))
    if len(Rules) != 1 or len(Dimensions) != 2:
        raise ValueError(
            f"Native {FeatureName} seed requires one coincidence and two driving dimensions"
        )
    Lines = OrderLines(Graph, Graph.ByClass("Line3D"))
    RuleValue, Anchor, Origin = ReadRectAnchor(Graph, Context, Rules, Lines)
    Bindings, Params, Relations = ReadMoveDims(Graph, Context, Dimensions, Lines)
    Normal = PointCoords(Lines[0].Fields["planeNormal"])
    if Normal not in ((0.0, 0.0, 1.0), (0.0, 0.0, -1.0)):
        raise ValueError(f"Native {FeatureName} seed lines are not in the XY plane")
    Coincidence = SketchRelation(
        RuleValue.Identity,
        ConstraintKind.KCoincident,
        (ConstraintRef(Anchor.Identity), ConstraintRef(Origin.Identity)),
    )
    Rectangle = RectSketchProof(
        Rules,
        Dimensions,
        Bindings,
        Params,
        Anchor,
        Origin,
        (Coincidence, *Relations),
        ReadRectUnits(Graph),
        Normal,
    )
    return Rectangle, ReadRectangle(Graph, Context, Rectangle)


# each saved driving dimension must have its own reciprocal sketch binding and actual ordered side operands
def ReadMoveDims(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Dimensions: tuple[NativeNode, ...],
    Lines: tuple[NativeNode, ...],
) -> tuple[tuple[NativeNode, ...], tuple[NativeNode, ...], tuple[SketchRelation, ...]]:
    Bindings = LinkedNodes(Graph, Context.SketchFeature, "dcParameters")
    if len(Bindings) != 2:
        raise ValueError("Native Move seed requires two distinct sketch bindings")
    Params = tuple(
        ResolveField(Graph, Value, "parameter", "Parameter") for Value in Bindings
    )
    for Binding, Param in zip(Bindings, Params, strict=True):
        RequireFields(
            Binding,
            {
                "rrOwnerFeature": LocalRef(Context.SketchFeature.ObjectId),
                "rParentFeature": LocalRef(Context.SketchFeature.ObjectId),
                "isActive": True,
                "isEdited": False,
                "isEliminated": False,
            },
        )
        RequireFields(
            Param,
            {
                "dcParameter": LocalRef(Binding.ObjectId),
                "unit": "mm",
                "isDriven": False,
                "isUserDefined": False,
            },
        )
        SameNumbers(
            (NumberValue(Binding.Fields["value"]),),
            (NumberValue(Param.Fields["value"]),),
        )
    Relations = tuple(
        ReadMoveDim(Graph, Context, Dimension, Binding, Param, Lines, AxisValue)
        for AxisValue, (Dimension, Binding, Param) in enumerate(
            zip(Dimensions, Bindings, Params, strict=True)
        )
    )
    Ranks = tuple(
        Value.Frame.Subjects[0].ObserverIndex
        for Value in Dimensions
        if Value.Frame.Subjects
    )
    if Ranks not in ((2, 3), (4, 5)):
        raise ValueError("Native Move dimension settings observers are unsupported")
    return Bindings, Params, Relations


# a dimension remains attached to its measured native edge even when the height is on the opposite side from the origin
def ReadMoveDim(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Dimension: NativeNode,
    Binding: NativeNode,
    Param: NativeNode,
    Lines: tuple[NativeNode, ...],
    AxisValue: int,
) -> SketchRelation:
    RequireFields(
        Dimension,
        {
            "constraintType": 1 << (22 + AxisValue),
            "ParentNode": LocalRef(Context.Sketch.ObjectId),
            "rParent": LocalRef(Context.Sketch.ObjectId),
            "dcParameter": LocalRef(Binding.ObjectId),
            "isSick": False,
            "isVisible": False,
            "rClientObject": None,
        },
    )
    Nodes = LinkedNodes(Graph, Dimension, "geometries")
    if len(Nodes) != 2 or any(Value.ClassName != "Point3D" for Value in Nodes):
        raise ValueError(
            "Native Move driving dimension requires two native point operands"
        )
    Matches = tuple(
        Value
        for Value in Lines
        if (
            ResolveField(Graph, Value, "rStartPoint", "Point3D"),
            ResolveField(Graph, Value, "rEndPoint", "Point3D"),
        )
        == Nodes
    )
    if len(Matches) != 1:
        raise ValueError("Native Move driving dimension is not one ordered source edge")
    Points = tuple(PointCoords(Value.Fields["point"]) for Value in Nodes)
    First, Second = Points
    Amount = NumberValue(Param.Fields["value"])
    if Amount <= 0 or any(
        First[Index] != Second[Index] for Index in range(3) if Index != AxisValue
    ):
        raise ValueError("Native Move driving dimension is not a positive aligned side")
    SameNumbers((Second[AxisValue] - First[AxisValue],), (Amount,))
    CheckMoveNotes(Dimension, Param, Points, AxisValue)
    CheckMoveFrame(Graph, Dimension, Nodes)
    KindValue = (
        ConstraintKind.KDistanceX if AxisValue == 0 else ConstraintKind.KDistanceY
    )
    return SketchRelation(
        Dimension.Identity,
        KindValue,
        tuple(ConstraintRef(Value.Identity) for Value in Nodes),
        parameter_id=Param.Identity,
    )


# annotation geometry is independently preserved and checked without recentering its user selected caption
def CheckMoveNotes(
    Dimension: NativeNode,
    Param: NativeNode,
    Points: tuple[tuple[float, float, float], ...],
    AxisValue: int,
) -> None:
    InfoValue = ObjectFields(Dimension.Fields["LinearDimensionInfo"])
    First, Second = Points
    SameNumbers(
        (NumberValue(InfoValue["length"]),), (NumberValue(Param.Fields["value"]),)
    )
    SameNumbers(PointCoords(InfoValue["startPoint"]), First)
    SameNumbers(PointCoords(InfoValue["endPoint"]), Second)
    SameNumbers(PointCoords(InfoValue["extnStartPoint"]), First)
    if (
        InfoValue["bDriven"] is not False
        or InfoValue["hasTextPoint"] is not True
        or InfoValue["isSingleArrow"] is not False
        or InfoValue["prefix"] != ""
        or InfoValue["text"] != Param.Fields["expression"]
        or SeriesItems(Dimension.Fields["RefPositions"]) != (0.0, 1.0)
    ):
        raise ValueError(
            "Native Move driving annotation differs from its owned parameter"
        )
    Plane = ObjectFields(InfoValue["plane"])
    if Plane["normalReversed"] is not False:
        raise ValueError("Native Move dimension plane is reversed")
    SameNumbers(PointCoords(Plane["origin"]), (0.0, 0.0, 0.0))
    SameNumbers(PointCoords(Plane["uAxis"]), (1.0, 0.0, 0.0))
    SameNumbers(PointCoords(Plane["vAxis"]), (0.0, 1.0, 0.0))
    Start = PointCoords(InfoValue["DimStartPoint"])
    Finish = PointCoords(InfoValue["DimEndPoint"])
    Caption = PointCoords(InfoValue["textPosition"])
    SameNumbers(
        (Start[AxisValue], Finish[AxisValue]), (First[AxisValue], Second[AxisValue])
    )
    SameNumbers(
        (
            Start[2],
            Finish[2],
            Caption[2],
            Finish[1 - AxisValue],
            Caption[1 - AxisValue],
        ),
        (0.0, 0.0, 0.0, Start[1 - AxisValue], Start[1 - AxisValue]),
    )
    CheckMoveColor(InfoValue["color"])
    CheckMoveColor(Dimension.Fields["color"])


# all saved annotation channels retain their actual bounded rgba values as native presentation metadata
def CheckMoveColor(Value: KEntityValue) -> None:
    Color = ObjectFields(Value)
    if set(Color) != {"red", "green", "blue", "alpha"} or any(
        not 0 <= NumberValue(Channel) <= 1 for Channel in Color.values()
    ):
        raise ValueError("Native Move dimension color is unsupported")


# the annotation observer frame must identify its two actual ordered point operands and native settings
def CheckMoveFrame(
    Graph: NativeGraph, Dimension: NativeNode, Nodes: tuple[NativeNode, ...]
) -> None:
    Subjects = Dimension.Frame.Subjects or ()
    if len(Subjects) != 3 or Dimension.Frame.RootId:
        raise ValueError(
            "Native Move dimension frame has unsupported observer ownership"
        )
    Actual = tuple(
        (Graph.Resolve(Value.Target), Value.ObserverIndex) for Value in Subjects
    )
    if Actual[0][0] != Graph.OneClass("CommonDataAssetSettings") or Actual[1:] != (
        (Nodes[0], 1),
        (Nodes[1], 0),
    ):
        raise ValueError(
            "Native Move dimension observers do not own its ordered operands"
        )
    if tuple(
        (Value.FieldName, Value.TypeName, Value.Value, Value.ElementName)
        for Value in Dimension.Frame.Metadata or ()
    ) != (
        ("EntityGenesis", "IntrinsicMetaTypeuint64", 0, ""),
    ):
        raise ValueError("Native Move dimension metadata is unsupported")
