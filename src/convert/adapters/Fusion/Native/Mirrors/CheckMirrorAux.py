from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrPast import CheckMirrPast
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Mirrors.Geometry.ReadMirrBody import ReadMirrBody
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrMass import CheckMirrMass
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrStates import (
    CheckMirrStates,
)
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrIds import CheckMirrIds
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrTags import CheckMirrTags
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrLinks import (
    CheckMirrLinks,
)
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrAttrs import (
    CheckMirrAttrs,
)
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrProg import CheckMirrProg
from convert.adapters.Fusion.Native.Mirrors.Snapshot.CheckMirrSnap import CheckMirrSnap
from convert.adapters.Fusion.Native.Mirrors.Snapshot.CheckSnapNames import (
    CheckSnapNames,
)
from convert.adapters.Fusion.Native.Mirrors.CheckMirrRefs import CheckMirrRefs
from convert.adapters.Fusion.Native.Moves.CheckMoveAux import CheckMoveExtras


# current history and all auxiliary cache roles must agree before the neutral mirror is admitted
def CheckMirrorAux(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Feature: NativeNode,
    Shape: RectGeometry,
    Proof: MirrorProof,
) -> dict[str, object]:
    CheckMirrRefs(Graph, Context, Proof)
    History, Handles = ReadMirrBody(Model, Graph, Context, Proof)
    CheckMirrPast(Graph, Context, Feature, Proof, Shape, History)
    Table = CheckMirrStates(Context, Feature, Shape, History, Handles)
    Operations = CheckMirrIds(Graph, Context, Feature, Proof)
    Finish = MakeLiveTable(History, IntegerValue(Feature.Fields["endModelHS"]))
    CheckMirrTags(Graph, Context, Proof, Shape, Finish, Handles, Operations)
    CheckMirrLinks(Finish, Shape, NumberValue(Context.Along.Fields["value"]), Handles)
    CheckMirrTags(Graph, Context, Proof, Shape, Table, Handles, Operations)
    CheckMirrLinks(Table, Shape, NumberValue(Context.Along.Fields["value"]), Handles)
    CheckMirrProg(Graph, Context, Feature, Proof, Shape, Operations)
    CheckMirrMass(Context, Shape, Proof)
    _, Saved, Roles = CheckMirrSnap(Model, Graph, Context, Proof, Shape)
    CheckMirrAttrs(Saved)
    CheckSnapNames(Graph, Context, Proof, Shape, Saved)
    CheckMoveExtras(Model, Graph)
    return {
        "fusion.mirror.current_body_projection": "strict_source_verified",
        "fusion.mirror.original_handle": Handles[0],
        "fusion.mirror.reflected_handle": Handles[1],
        "fusion.mirror.current_state": Table.StateId,
        "fusion.mirror.snapshot_role_sizes": tuple(len(Value) for Value in Roles),
        "fusion.read_only": True,
    }
