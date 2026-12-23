from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Moves.CheckMoveAttrs import ReadMoveAttrs
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Projection.ProjectRectangle import (
    ProjectBody,
    ProjectFeatures,
    ProjectSketch,
)
from convert.adapters.Fusion.Native.Projection.ReadMaterial import ReadMaterial
from convert.adapters.Fusion.Native.Scales.CheckScaleAux import CheckScaleAux
from convert.adapters.Fusion.Native.Scales.ReadScaleGraph import ReadScaleGraph
from convert.adapters.Fusion.Native.Scales.SelectScale import SelectScale
from convert.adapters.Fusion.State.EncodeState import EncodeState
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Geometry.Scale.ScalePrism import BuildScalePrism
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordSource import CadSource
from interchange.Records.RecordTopology import TopologyCounts


# only complete checked scale semantics and independently matched geometry enter the public document while preserving native state and writer refusal
def ProjectScale(
    Model: DocumentModel, Source: CadSource, Graph: NativeGraph
) -> CadDocument:
    Context, ScaleValue = SelectScale(Graph)
    Rectangle, Shape = ReadMoveSketch(Graph, Context)
    AttributeNodes, Attributes = ReadMoveAttrs(Graph)
    Proof = ReadScaleGraph(Model, Graph, Context, ScaleValue, Rectangle, AttributeNodes)
    Material = ReadMaterial(Graph, Context, Model)
    _, Original = ProjectBody(Context, Shape, Material.id)
    Geometry, Volume, AreaValue, Bounds = BuildScalePrism(
        Context.BodyNode.Identity,
        Shape.Lines,
        KTransformIdentity,
        NumberValue(Context.Along.Fields["value"]) * 10,
        Proof.Factors,
        Proof.Center,
    )
    Evidence = CheckScaleAux(Model, Graph, Context, ScaleValue, Shape, Proof, Geometry)
    Sketch = ProjectSketch(Context, Shape, Rectangle)
    Sketch = Replace(
        Sketch,
        attributes={
            **Sketch.attributes,
            "fusion.actual_constraints_complete": True,
            "fusion.underconstrained": True,
        },
    )
    Feature = Replace(Proof.Feature, OutputBodyIds=(Original.id,))
    Counts = TopologyCounts(
        1,
        len(Geometry.shells),
        len(Geometry.faces),
        len(Geometry.edges),
        len(Geometry.vertices),
        Volume,
        AreaValue,
        Bounds,
        True,
    )
    BodyValue = Replace(
        Original,
        final_feature_id=Feature.id,
        topology=Counts,
        attributes={**Original.attributes, **Evidence},
    )
    Title = dict(Model.Asset.Properties).get("documentName", "")
    Document = CadDocument(
        Source,
        (Configuration("default", Title, True),),
        Proof.Parameters,
        (SupportPlane(Context.Plane.Identity, "XY", KTransformIdentity),),
        (Sketch,),
        Proof.Selections,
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
