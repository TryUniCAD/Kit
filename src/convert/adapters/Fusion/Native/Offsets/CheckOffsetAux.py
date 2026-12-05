from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import CheckIdentity
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import CheckMoveExtras
from convert.adapters.Fusion.Native.Offsets.CheckOffsetBrep import CheckOffsetBrep
from convert.adapters.Fusion.Native.Offsets.CheckOffsetMass import CheckOffsetMass
from convert.adapters.Fusion.Native.Offsets.CheckOffsetSnap import CheckOffsetSnap
from convert.adapters.Fusion.Native.Offsets.OffsetProof import OffsetProof
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from interchange.brep.Topology.BrepModel import BrepModel


# snapshots physical mass graphics configurations and all source selection caches require independent ownership checks before projection succeeds
def CheckOffsetAux(
    Model: DocumentModel,
    Graph: NativeGraph,
    Proof: OffsetProof,
    Shape: RectGeometry,
    Geometry: BrepModel,
) -> dict[str, object]:
    Ordinal = CheckOffsetBrep(Proof, Shape, Geometry)
    CheckOffsetMass(Proof, Shape)
    CheckOffsetSnap(Model, Graph, Proof, Shape)
    CheckMoveExtras(Model, Graph)
    Place = ResolveField(
        Graph, Proof.Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix"
    )
    (Profile,) = LinkedNodes(Graph, Proof.Context.Extrude, "profileDataRefs")
    Matrices = tuple(
        Cache
        for Owner in (Place, Profile, Proof.Target)
        for Cache in LinkedNodes(Graph, Owner, "caches")
    )
    SameNodes(Matrices, Graph.ByClass("ETCachedMatrix3d"))
    for Cache in Matrices:
        RequireFields(Cache, {"progenitor": None})
        CheckIdentity(Cache.Fields["rCachedGeometry"])
        CheckIdentity(Cache.Fields["sketchTransf"])
    CheckOffsetWork(Graph, Proof)
    return {
        "fusion.asm_body_ordinal": Ordinal,
        "fusion.offset.start_history_state": Proof.Table.StateId,
        "fusion.offset.end_history_state": Proof.History.Stream.CurrentStateId,
        "fusion.offset.input_face_slot": Proof.FaceValue.FaceRef,
        "fusion.read_only": True,
    }


# source datum recipes and their cached plane must identify the same actual native work plane
def CheckOffsetWork(Graph: NativeGraph, Proof: OffsetProof) -> None:
    Place = ResolveField(
        Graph, Proof.Context.SketchFeature, "rSketchPlaneMatrix", "DRMatrix"
    )
    (PlaneRef,) = LinkedNodes(Graph, Place, "dataRefs")
    PlaneRecipe = ResolveField(Graph, PlaneRef, "rRecipe", "EntityRecipe")
    Plane = Graph.ResolveId(PlaneRecipe.Fields["m_entityId"])
    if Plane.ClassName != "WorkPlane":
        raise ValueError("Offset source plane recipe does not select a work plane")
    (Cache,) = LinkedNodes(Graph, PlaneRef, "caches")
    SameNodes((Cache,), Graph.ByClass("ETCachedPlane"))
    if Cache.Fields["rCachedGeometry"] != Plane.Fields["plane"]:
        raise ValueError("Offset source plane cache differs from its owned datum")
    CheckIdentity(Cache.Fields["sketchTransf"])
    Owner = ResolveField(Graph, Cache, "progenitor", "EntityProgenitor")
    RequireFields(Owner, {"rParent": None})
    SavedRecipe = ResolveField(Graph, Owner, "m_entityRecipe", "EntityRecipe")
    RequireFields(SavedRecipe, {"m_entityId": Plane.ObjectId})
    SameNodes((Owner,), Graph.ByClass("EntityProgenitor"))
    SameNodes((PlaneRecipe, SavedRecipe), Graph.ByClass("EntityRecipe"))
