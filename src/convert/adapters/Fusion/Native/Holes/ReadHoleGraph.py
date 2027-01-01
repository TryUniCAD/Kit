from convert.adapters.Fusion.Native.Graph.GraphChecks import RequireFields, ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue, TextValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Holes.CheckHoleTypes import CheckHoleTypes
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.adapters.Fusion.Native.Holes.ReadHolePicks import (
    ReadBodyPick,
    ReadHolePicks,
)
from convert.adapters.Fusion.Native.Holes.Geometry.HoleShape import HoleShape
from convert.adapters.Fusion.Native.Moves.CheckMoveGraph import ReadMoveParams
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.Holes.ReadHoleSupport import ReadHoleSupport
from convert.Formats.Fusion.Holes.ReadHolePlace import ReadHolePlace
from convert.Formats.Fusion.Holes.CheckHoleInputs import CheckHoleInputs
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Features.Hole.FeatureBoundHole import BoundHole
from interchange.Features.Hole.BoundHoleValues import GetHoleValues
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.FeatureExtrude import ExtrudeEnd
from interchange.geometry.Models.VectorSpace import SpaceVector


# checked native controls and historical support become a live bounded hole before any final geometry is accepted
def ReadHoleGraph(
    Model: DocumentModel,
    Graph: NativeGraph,
    Rectangle: RectSketchProof,
    Stock: RectGeometry,
) -> HoleGraphProof:
    CheckHoleTypes(Model)
    Proof, Boundary, BodyTag = ReadHoleSupport(Model, Graph)
    CheckHoleInputs(Graph, Proof)
    Bindings = tuple(
        ResolveField(Graph, Proof.Feature, FieldName, "DcDoubleParameter")
        for FieldName in ("rHoleDiameter", "rHoleDepth", "rTipAngle")
    )
    Params = ReadMoveParams(Graph, Proof.Context, Proof.Feature, Rectangle, Bindings)
    FrameValue, Coordinates, Position, Direction = ReadHolePlace(Proof, Boundary)
    Selections = ReadHolePicks(
        Proof,
        Boundary,
        ReadBodyPick(Model, Proof, BodyTag),
        FrameValue,
        Coordinates,
        Position,
    )
    Controls = tuple(
        ResolveField(Graph, Value, "parameter", "Parameter").Identity
        for Value in Bindings
    )
    Definition = BoundHole(
        Controls[0],
        Controls[1],
        Controls[2],
        (Selections[0].id,),
        Selections[1].id,
        Selections[2].id,
        Direction,
        ExtrudeEnd.KBlind,
        "non_associative_point",
    )
    Feature = FeatureStep(
        Proof.Feature.Identity,
        TextValue(Proof.Feature.Fields["featureUserName"])
        or TextValue(Proof.Feature.Fields["featureBaseName"]),
        FeatureKind.KHole,
        2,
        input_feature_ids=(Proof.Context.Extrude.Identity,),
        parameter_ids=Controls,
        operation=BooleanOp.KCutOperation,
        definition=Definition,
        selection_ids=tuple(Value.id for Value in Selections),
    )
    Diameter, DepthValue, _, PointValue, _ = GetHoleValues(
        Feature,
        Definition,
        {Value.id: Value for Value in Params},
        {Value.id: Value for Value in Selections},
    )
    Shape = HoleShape(
        SpaceVector(*Stock.BasePoint),
        Stock.Width,
        Stock.Depth,
        NumberValue(Proof.Context.Along.Fields["value"]) * 10,
        PointValue,
        Diameter / 2,
        DepthValue,
    )
    RequireFields(
        Proof.Feature,
        {
            "associationId": "00000000-0000-0000-0000-000000000000",
            "bLockedForTimelineReorder": False,
            "bLockedForTimelineRoll": False,
            "fastenerFamily": "",
            "fastenerFit": "",
            "fastenerSize": "",
            "fastenerType": "",
        },
    )
    return HoleGraphProof(Proof, Params, Feature, Selections, Shape)
