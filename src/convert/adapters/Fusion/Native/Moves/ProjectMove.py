from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Moves.SelectMove import SelectMove
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Moves.CheckMoveAttrs import ReadMoveAttrs
from convert.adapters.Fusion.Native.Moves.CheckMoveGraph import ReadMoveGraph
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import CheckMoveAux
from convert.adapters.Fusion.Native.Projection.ProjectRectangle import (
    ProjectBody,
    ProjectFeatures,
    ProjectSketch,
)
from convert.adapters.Fusion.Native.Projection.ReadMaterial import ReadMaterial
from convert.adapters.Fusion.State.EncodeState import EncodeState
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordSource import CadSource


# strict move projection composes only fully checked live semantics while retaining the complete native state and writer refusal
def ProjectMove(
    Model: DocumentModel, Source: CadSource, Graph: NativeGraph
) -> CadDocument:
    Context, MoveValue = SelectMove(Graph)
    Rectangle, Shape = ReadMoveSketch(Graph, Context)
    AttributeNodes, Attributes = ReadMoveAttrs(Graph)
    Proof = ReadMoveGraph(Model, Graph, Context, MoveValue, Rectangle, AttributeNodes)
    Material = ReadMaterial(Graph, Context, Model)
    Original, _ = ProjectBody(Context, Shape, Material.id)
    Geometry, BodyValue = ProjectBody(
        Context,
        Shape,
        Material.id,
        FrameValue=Replace(KTransformIdentity, origin=Proof.Shift),
    )
    Evidence = CheckMoveAux(
        Model, Graph, Context, MoveValue, Shape, Proof, Original, Geometry
    )
    Sketch = ProjectSketch(Context, Shape, Rectangle)
    Sketch = Replace(
        Sketch,
        attributes={
            **Sketch.attributes,
            "fusion.actual_constraints_complete": True,
            "fusion.underconstrained": True,
        },
    )
    SourceFeatures = ProjectFeatures(Graph, Context, Rectangle)
    Feature = Replace(Proof.Feature, OutputBodyIds=(BodyValue.id,))
    Title = dict(Model.Asset.Properties).get("documentName", "")
    Document = CadDocument(
        Source,
        (Configuration("default", Title, True),),
        Proof.Parameters,
        (SupportPlane(Context.Plane.Identity, "XY", KTransformIdentity),),
        (Sketch,),
        (Proof.Selection,),
        (*SourceFeatures, Feature),
        (
            Replace(
                BodyValue,
                final_feature_id=Feature.id,
                attributes={**BodyValue.attributes, **Evidence},
            ),
        ),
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
