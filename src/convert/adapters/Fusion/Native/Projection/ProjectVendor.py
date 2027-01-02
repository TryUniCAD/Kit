from convert.adapters.Fusion.Native.Mirrors.ProjectMirror import ProjectMirror
from convert.adapters.Fusion.Native.Holes.ProjectHole import ProjectHole
from convert.adapters.Fusion.Native.Offsets.ProjectOffset import ProjectOffset
from convert.adapters.Fusion.Native.Cuts.ProjectBoundary import ProjectBoundary
from convert.adapters.Fusion.Native.Circular.ProjectCircular import ProjectCircular
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Projection.ProjectPrism import ProjectPrism
from convert.adapters.Fusion.Native.Moves.ProjectMove import ProjectMove
from convert.adapters.Fusion.Native.Scales.ProjectScale import ProjectScale
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordSource import CadSource


# project vendor needs an explicit validity boundary so public document claims remain grounded in native records
def ProjectVendor(Model: DocumentModel, Source: CadSource) -> CadDocument:
    if Model.Meshes or not (
        Model.Graphics is not None or Model.Snapshots or Model.Configurations
    ):
        raise ValueError(
            "Native-state version 2 requires the qualified auxiliary-bearing profile"
        )
    Graph = BuildGraph(Model)
    if Graph.ByClass("DcMirrorPattern"):
        return ProjectMirror(Model, Source, Graph)
    if Graph.ByClass("DcMoveFeature"):
        return ProjectMove(Model, Source, Graph)
    if Graph.ByClass("DcScaleFeature"):
        return ProjectScale(Model, Source, Graph)
    if Graph.ByClass("DcHoleFeature"):
        return ProjectHole(Model, Source, Graph)
    if Graph.ByClass("DcOffsetFacesFeature"):
        return ProjectOffset(Model, Source, Graph)
    Extrusions = Graph.ByClass("DcExtrudeFeature")
    if len(Extrusions) == 2 and any(
        Value.Fields["booleanOperation"] == 2 for Value in Extrusions
    ):
        return ProjectBoundary(Model, Source, Graph)
    if Graph.ByClass("CircArc3D"):
        return ProjectCircular(Model, Source, Graph)
    return ProjectPrism(Model, Source, Graph)
