from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.adapters.Fusion.Native.Holes.Geometry.CheckHoleCensus import (
    CheckHoleCensus,
)
from convert.adapters.Fusion.Native.Holes.Geometry.CheckHoleShape import CheckHoleShape
from convert.adapters.Fusion.Native.Holes.Geometry.HoleBodyState import HoleBodyState
from convert.adapters.Fusion.Native.Holes.Geometry.MapHoleBody import (
    MapHoleEdges,
    MapHoleFaces,
)
from convert.adapters.Fusion.Native.Holes.Geometry.ReadHoleState import ReadHoleState
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from interchange.brep.Topology.BrepModel import BrepModel


# the exact terminal journal state must independently reproduce all authored stock and blind hole geometry
def ReadHoleBody(Proof: HoleGraphProof) -> tuple[BrepModel, HoleBodyState]:
    Source = Proof.Source
    if Source.History.Stream.CurrentStateId != Source.History.Stream.MaxStateId:
        raise ValueError(
            "Hole strict projection requires the terminal saved journal state"
        )
    Table = MakeLiveTable(Source.History, Source.History.Stream.CurrentStateId)
    if (
        RequireLive(Table, Source.BodySlot, BodyNode).Prefix.EntityTag
        != RequireLive(Source.Table, Source.BodySlot, BodyNode).Prefix.EntityTag
    ):
        raise ValueError(
            "Hole final body handle differs from its owned serializer and predecessor"
        )
    State = ReadHoleState(Table, Source.BodySlot)
    CheckHoleCensus(State)
    BodyId = Source.Context.BodyNode.Identity
    Geometry = MapHoleFaces(State, BodyId, MapHoleEdges(State, BodyId))
    Geometry = CheckHoleShape(Geometry, Proof.Shape)
    Errors = Geometry.GetErrors(frozenset((BodyId,)))
    if Errors:
        raise ValueError("Hole neutral solid is invalid: " + "; ".join(Errors))
    return Geometry, State
