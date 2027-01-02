from interchange.Features.Mirrors.BoundMirror import BoundMirror
from convert.adapters.Fusion.Native.Mirrors.CheckMirrTypes import CheckMirrTypes
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from interchange.Records.RecordSource import CadSource
from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue, TextValue
from convert.adapters.Fusion.Native.Mirrors.SelectMirror import SelectMirror
from convert.adapters.Fusion.Native.Mirrors.ReadMirrGraph import ReadMirrGraph
from convert.adapters.Fusion.Native.Mirrors.CheckMirrBase import CheckMirrBase
from convert.adapters.Fusion.Native.Mirrors.CheckMirrorAux import CheckMirrorAux
from convert.adapters.Fusion.Native.Mirrors.Geometry.BuildMirrBody import BuildMirrBody
from convert.adapters.Fusion.Native.Moves.CheckMoveAttrs import ReadMoveAttrs
from convert.adapters.Fusion.Native.Moves.CheckMoveSketch import ReadMoveSketch
from convert.adapters.Fusion.Native.Projection.ProjectRectangle import (
    ProjectBody,
    ProjectFeatures,
    ProjectSketch,
)
from convert.adapters.Fusion.Native.Projection.ReadMaterial import ReadMaterial
from convert.adapters.Fusion.State.EncodeState import EncodeState
from convert.Formats.Fusion.Revolves.JoinRevModels import JoinRevModels
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureBody import DesignBody
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordTopology import TopologyCounts
from interchange.Features.Mirrors.GetMirrorValues import GetMirrorValues


# strict public mirror decoding admits only complete checked live intent and independently reconstructed dual solid geometry
def ProjectMirror(
    Model: DocumentModel, Source: CadSource, Graph: NativeGraph
) -> CadDocument:
    CheckMirrTypes(Model)
    Context, Feature = SelectMirror(Graph)
    Rectangle, Shape = ReadMoveSketch(Graph, Context, "Mirror")
    AttributeNodes, Attributes = ReadMoveAttrs(Graph)
    CheckMirrBase(Model, Graph, Context, Feature, Rectangle, AttributeNodes)
    Proof = ReadMirrGraph(Graph, Context, Feature, Rectangle)
    Evidence = CheckMirrorAux(Model, Graph, Context, Feature, Shape, Proof)
    Material = ReadMaterial(Graph, Context, Model)
    if (
        ReadMaterial(
            Graph, Replace(Context, BodyNode=Proof.Result, DcBody=Proof.Anchor), Model
        )
        != Material
    ):
        raise ValueError(
            "Mirror bodies require the same checked physical material and appearance"
        )
    SeedGeometry, Original = ProjectBody(Context, Shape, Material.id)
    CopyGeometry, Volume, AreaValue, Bounds = BuildMirrBody(
        Proof.Result.Identity, Shape, NumberValue(Context.Along.Fields["value"]) * 10
    )
    Reflected = DesignBody(
        Proof.Result.Identity,
        TextValue(Proof.Result.Fields["userName"]),
        Feature.Identity,
        TopologyCounts(1, 1, 6, 12, 8, Volume, AreaValue, Bounds, True),
        Material.id,
        attributes={"creation_index": Proof.Result.Fields["creationIndex"], **Evidence},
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
    Features = ProjectFeatures(Graph, Context, Rectangle)
    Features = (
        Features[0],
        Replace(Features[1], OutputBodyIds=(Original.id,)),
        Proof.Feature,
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
        Proof.Selections,
        Features,
        (
            Replace(
                Original,
                final_feature_id=Feature.Identity,
                attributes={**Original.attributes, **Evidence},
            ),
            Reflected,
        ),
        brep=JoinRevModels((SeedGeometry, CopyGeometry)),
        materials=(Material,),
        metadata={
            "fusion.native_state": {"version": 2, "model": EncodeState(Model)},
            "fusion.read_only": True,
            "fusion.api_attributes": Attributes,
            "fusion.source_sketch_underconstrained": True,
        },
    )
    if not isinstance(Proof.Feature.definition, BoundMirror):
        raise ValueError("Mirror definition was not checked")
    GetMirrorValues(
        Proof.Feature,
        Proof.Feature.definition,
        {Value.id: Value for Value in Proof.Parameters},
        {Value.id: Value for Value in Proof.Selections},
    )
    Document.AssertValid()
    return Document
