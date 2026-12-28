from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Moves.CheckMoveAttrs import ReadMoveAttrs
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Offsets.CheckOffsetAux import CheckOffsetAux
from convert.adapters.Fusion.Native.Offsets.ReadOffsetGraph import ReadOffsetGraph
from convert.adapters.Fusion.Native.Offsets.SelectOffset import SelectOffset
from convert.adapters.Fusion.Native.Projection.ProjectRectangle import (
    ProjectBody,
    ProjectFeatures,
    ProjectSketch,
)
from convert.adapters.Fusion.Native.Projection.ReadMaterial import ReadMaterial
from convert.adapters.Fusion.State.EncodeState import EncodeState
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.Selection import SelectPathElem
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordSource import CadSource


# complete checked positive top face offset semantics retain live selection parameters predecessor history and independently verified current geometry
def ProjectOffset(
    Model: DocumentModel, Source: CadSource, Graph: NativeGraph
) -> CadDocument:
    Context, OffsetValue = SelectOffset(Graph)
    Rectangle, Shape = ReadMoveSketch(Graph, Context, "Offset")
    AttributeNodes, Attributes = ReadMoveAttrs(Graph)
    Proof = ReadOffsetGraph(
        Model, Graph, Context, OffsetValue, Rectangle, AttributeNodes
    )
    Material = ReadMaterial(Graph, Context, Model)
    Depth = NumberValue(Context.Along.Fields["value"]) * 10
    Geometry, BodyValue = ProjectBody(
        Context, Shape, Material.id, DepthSpan=(0.0, Depth + Proof.Distance)
    )
    Evidence = CheckOffsetAux(Model, Graph, Proof, Shape, Geometry)
    Sketch = ProjectSketch(Context, Shape, Rectangle)
    Sketch = Replace(
        Sketch,
        attributes={
            **Sketch.attributes,
            "fusion.actual_constraints_complete": True,
            "fusion.underconstrained": True,
        },
    )
    SelectionValue = Replace(
        Proof.Selection,
        path=(
            SelectPathElem("body", BodyValue.id),
            SelectPathElem("face", f"{BodyValue.id}-prism-face-1"),
        ),
    )
    Features = ProjectFeatures(Graph, Context, Rectangle)
    Features = (
        Features[0],
        Replace(Features[1], OutputBodyIds=(BodyValue.id,)),
        Replace(Proof.Feature, OutputBodyIds=(BodyValue.id,)),
    )
    Document = CadDocument(
        Source,
        (
            Configuration(
                "default", dict(Model.Asset.Properties).get("documentName", ""), True
            ),
        ),
        Proof.Parameters,
        (SupportPlane(Context.Plane.Identity, "XY", KTransformIdentity),),
        (Sketch,),
        (SelectionValue,),
        Features,
        (
            Replace(
                BodyValue,
                final_feature_id=Proof.Feature.id,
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
