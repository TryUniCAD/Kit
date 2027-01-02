from convert.adapters.solidworks.Archive.Construction.BodyScope.MakeBodyRef import (
    MakeBodyRef,
)
from convert.adapters.solidworks.Archive.Construction.Model.RequireRootNode import (
    RequireRootNode,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    ReadRows,
    RequireRecord,
)
from convert.adapters.solidworks.Core.Preparation.Joined.JoinAtomId import JoinAtomId
from convert.adapters.solidworks.Core.Preparation.StockCut.StockBossGraph import (
    StockBossGraph,
)


# the raised boss consumes the actual plate while both results remain available to feature history
def BindJoinBodyMut(
    RootValue: ArchiveNode, Plate: StockBossGraph, Raised: StockBossGraph
) -> ArchiveNode:
    RequireRootNode(RootValue, "moPart_c")
    PlateId = JoinAtomId(RootValue, Plate, IsPlate=True)
    RaisedId = JoinAtomId(RootValue, Raised, IsPlate=False)
    Manager = RequireRecord(RootValue.FieldsValue.get("fd88"))
    Members = tuple(Entry.get("o") for Entry in ReadRows(Manager.get("atoms")))
    if (
        Members != (Plate.AtomValue, Raised.AtomValue)
        or FieldInt(Manager, "n6c") != len(Members)
        or FieldInt(Manager, "f260") != RaisedId
        or RaisedId != PlateId + 1
        or FieldInt(Plate.FeatureValue.FieldsValue, "f08")
        == FieldInt(Raised.FeatureValue.FieldsValue, "f08")
    ):
        raise ValueError("joined bosses require their ordered part atom chain")
    Wrapper = MakeBodyRef(RootValue, Plate.FeatureValue, Plate.AtomValue)
    Plate.FeatureValue.FieldsValue["f544"] = 1
    Raised.FeatureValue.FieldsValue.update(
        f544=1,
        has_f548=1,
        f548={"n": 1, "items": [{"o": Wrapper}]},
        has_f530=1,
        f530={"n": 1, "items": [{"o": Plate.AtomValue}]},
    )
    Plate.AtomValue.FieldsValue["f144"] = 1
    return Wrapper
