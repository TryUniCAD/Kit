from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.GraphValues import TextValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Holes.CheckHoleAux import CheckHoleAux
from convert.adapters.Fusion.Native.Holes.CheckHoleDeps import CheckHoleDeps
from convert.adapters.Fusion.Native.Holes.CheckHoleMass import CheckHoleMass
from convert.adapters.Fusion.Native.Holes.CheckHoleNodes import CheckHoleNodes
from convert.adapters.Fusion.Native.Holes.CheckHoleSource import CheckHoleSource
from convert.adapters.Fusion.Native.Holes.CheckHoleTags import CheckHoleTags
from convert.adapters.Fusion.Native.Holes.ReadHoleBody import ReadHoleBody
from convert.adapters.Fusion.Native.Holes.ReadHoleGraph import ReadHoleGraph
from convert.adapters.Fusion.Native.Holes.Geometry.HoleMeasures import HoleMeasures
from convert.adapters.Fusion.Native.Moves.CheckMoveAttrs import ReadMoveAttrs
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import ReadMoveSnap
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Projection.ProjectRectangle import (
    ProjectFeatures,
    ProjectSketch,
)
from convert.adapters.Fusion.Native.Projection.ReadMaterial import ReadMaterial
from convert.adapters.Fusion.State.EncodeState import EncodeState
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.Holes.SelectHole import SelectHole
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureBody import DesignBody
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordSource import CadSource
from interchange.Records.RecordTopology import TopologyCounts


# strict hole projection requires complete live intent source lineage final topology and every auxiliary cache role together
def ProjectHole(
    Model: DocumentModel, Source: CadSource, Graph: NativeGraph
) -> CadDocument:
    Context, _ = SelectHole(Graph)
    Rectangle, Stock = ReadMoveSketch(Graph, Context, "Hole")
    AttributeNodes, Attributes = ReadMoveAttrs(Graph)
    Proof = ReadHoleGraph(Model, Graph, Rectangle, Stock)
    CheckHoleDeps(Graph, Proof, Rectangle)
    CheckHoleNodes(Graph, Proof)
    CheckHoleSource(Model, Graph, Proof, Rectangle, Stock, AttributeNodes)
    Geometry, State = ReadHoleBody(Proof)
    CheckHoleMass(Proof)
    Evidence = CheckHoleAux(Model, Graph, Proof, Stock)
    Snapshot = ReadMoveSnap(Model)
    Slots = tuple(range(len(Snapshot.Entities)))
    CheckHoleTags(
        Graph,
        Proof,
        State,
        LiveTable(State.Table.StateId, Snapshot.Entities, Slots, Slots, Slots),
    )
    Material = ReadMaterial(Graph, Context, Model)
    Volume, AreaValue, Center, Bounds = HoleMeasures(Proof.Shape)
    Feature = Replace(
        Proof.Feature,
        OutputBodyIds=(Context.BodyNode.Identity,),
        attributes={
            **Proof.Feature.attributes,
            "fusion.hole.current_body_projection": "strict_source_verified",
            "fusion.hole.intent_profile": "simple_blind_flat_nonassociative_point",
        },
    )
    BodyValue = DesignBody(
        Context.BodyNode.Identity,
        TextValue(Context.BodyNode.Fields["userName"]),
        Feature.id,
        TopologyCounts(
            1,
            1,
            len(Geometry.faces),
            len(Geometry.edges),
            len(Geometry.vertices),
            Volume,
            AreaValue,
            Bounds,
            True,
        ),
        Material.id,
        attributes={
            **Evidence,
            "fusion.center_mm": (Center.x, Center.y, Center.z),
            "creation_index": Context.BodyNode.Fields["creationIndex"],
        },
    )
    Sketch = ProjectSketch(Context, Stock, Rectangle)
    Sketch = Replace(
        Sketch,
        attributes={
            **Sketch.attributes,
            "fusion.actual_constraints_complete": True,
            "fusion.underconstrained": True,
        },
    )
    Selections = (
        Replace(
            Proof.Selections[0],
            query={
                **Proof.Selections[0].query,
                "result_body_id": Context.BodyNode.Identity,
            },
        ),
        *Proof.Selections[1:],
    )
    Title = dict(Model.Asset.Properties).get("documentName", "")
    Document = CadDocument(
        Source,
        (Configuration("default", Title, True),),
        Proof.Parameters,
        (SupportPlane(Context.Plane.Identity, "XY", KTransformIdentity),),
        (Sketch,),
        Selections,
        (*ProjectFeatures(Graph, Context, Rectangle), Feature),
        (BodyValue,),
        brep=Geometry,
        materials=(Material,),
        metadata={
            "fusion.native_state": {"version": 2, "model": EncodeState(Model)},
            "fusion.read_only": True,
            "fusion.api_attributes": Attributes,
            "fusion.source_sketch_underconstrained": True,
        },
    )
    Document.AssertValid()
    return Document
