from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.adapters.Fusion.Native.Graph.GraphChecks import RequireFields
from convert.adapters.Fusion.Native.Graph.GraphValues import ObjectFields
from convert.adapters.Fusion.Native.Policy.CheckAssembly import CheckAssembly
from convert.adapters.Fusion.Native.Policy.CheckClasses import CheckClasses
from convert.adapters.Fusion.Native.Policy.CheckContainers import CheckContainers
from convert.adapters.Fusion.Native.Policy.CheckExtrusion import CheckExtrusion
from convert.adapters.Fusion.Native.Policy.CheckFeature import CheckFeature
from convert.adapters.Fusion.Native.Policy.CheckPlacement import CheckPlacement
from convert.adapters.Fusion.Native.Policy.CheckScopes import CheckScopes
from convert.adapters.Fusion.Native.Rectangle.CheckRegion import CheckRegion
from convert.adapters.Fusion.Native.Mirrors.CheckMirrTypes import CheckMirrTypes
from convert.adapters.Fusion.Native.Mirrors.CheckMirrNodes import CheckMirrNodes


# the mirror extension retains every unchanged source assembly sketch extrusion class and placement guard
def CheckMirrBase(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
    Rectangle: RectSketchProof,
    Attributes: tuple[NativeNode, ...],
) -> None:
    CheckMirrTypes(Model)
    Extra = (
        "DcMirrorPattern",
        "DcMirrorPatternData",
        "DcPatternSource",
        "DcPatternBodyOccurrence",
        "DcIntParameter",
        "DRBody",
        "ASMRecipe",
        *(Value.ClassName for Value in Attributes),
    )
    CheckClasses(Graph, Rectangle=Rectangle, Additional=Extra)
    CheckAssembly(Graph, Context)
    CheckContainers(Graph, Context)
    CheckPlacement(Graph, Context, Rectangle=Rectangle, Scoped=True)
    for NodeValue in (Context.SketchFeature, Context.Extrude, Feature):
        CheckFeature(Graph, NodeValue)
    CheckExtrusion(Graph, Context)
    CheckScopes(Graph, Context, Model.Asset.AssetId)
    CheckRegion(
        Graph, Context, Graph.ByClass("Line3D"), Model.Asset.AssetId, Scoped=True
    )
    RequireFields(Feature, {"rParentFeature": None})
    CheckMirrNodes(Graph, Context)
    if any(
        Value != -1.0
        for Value in ObjectFields(Context.Component.Fields["massProperties"]).values()
    ):
        raise ValueError("Mirror component mass overrides are unsupported")
