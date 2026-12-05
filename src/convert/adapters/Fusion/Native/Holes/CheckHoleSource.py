from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.adapters.Fusion.Native.Policy.CheckGraph import CheckBase
from convert.adapters.Fusion.Native.Policy.CheckExtrusion import CheckExtrusion
from convert.adapters.Fusion.Native.Policy.CheckFeature import CheckFeature
from convert.adapters.Fusion.Native.Policy.CheckScopes import CheckScopes
from convert.adapters.Fusion.Native.Rectangle.CheckRegion import CheckRegion
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel


# the bounded feature extension must exhaust the unchanged strict source class and ownership policies
def CheckHoleSource(
    Model: DocumentModel,
    Graph: NativeGraph,
    Proof: HoleGraphProof,
    Rectangle: RectSketchProof,
    Stock: RectGeometry,
    Attributes: tuple[NativeNode, ...],
) -> None:
    Source = Proof.Source
    Context = Source.Context
    Additional = (
        "DcHoleFeature",
        "DRBody",
        "DRPoint",
        "DRVector",
        "BrepRef",
        "ASMRecipe",
        "DcHoleToolBody",
        *(Value.ClassName for Value in Attributes),
    )
    CheckBase(Graph, Context, Rectangle=Rectangle, Additional=Additional)
    CheckRegion(Graph, Context, Stock.LineNodes, Model.Asset.AssetId, Scoped=True)
    CheckFeature(Graph, Context.Extrude)
    CheckFeature(Graph, Source.Feature)
    CheckExtrusion(Graph, Context)
    CheckScopes(Graph, Context, Model.Asset.AssetId)
    SameNodes(Graph.ByClass("DcHoleFeature"), (Source.Feature,))
    SameNodes(Graph.ByClass("DRBody"), (Source.Backend,))
    SameNodes(Graph.ByClass("DRPoint"), (Source.Origin,))
    SameNodes(Graph.ByClass("DRVector"), (Source.AxisValue,))
    ToolValue = ResolveField(Graph, Source.Feature, "rHoleToolBody", "DcHoleToolBody")
    SameNodes(Graph.ByClass("DcHoleToolBody"), (ToolValue,))
    SameNodes(
        Graph.ByClass("ASMRecipe"),
        tuple(
            ResolveField(Graph, Value, "rRecipe", "ASMRecipe")
            for Value in (Source.Backend, Source.PointRef, Source.AxisRef)
        ),
    )
    RequireFields(Context.DcBody, {"isEliminated": False})
