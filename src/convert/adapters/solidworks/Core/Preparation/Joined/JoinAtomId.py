from convert.adapters.solidworks.Archive.Construction.Model.RequireRootNode import (
    RequireRootNode,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    ReadRows,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.StockBossGraph import (
    StockBossGraph,
)
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadOutputAtom import (
    ReadOutputAtom,
)


# a numeric result id cannot prove that the local producer owns a fresh unconsumed solid
def JoinAtomId(
    RootValue: ArchiveNode, BossValue: StockBossGraph, *, IsPlate: bool
) -> int:
    Feature = BossValue.FeatureValue
    RequireRootNode(Feature, "moExtrusion_c" if IsPlate else "moICE_c")
    Fields = Feature.FieldsValue
    FeatureId = FieldInt(Fields, "f08")
    Output = ReadOutputAtom(Feature)
    State = Output.FieldsValue
    AtomId = FieldInt(State, "f140")
    if (
        Fields.get("owner") is not RootValue
        or FieldInt(Fields, "f810") != (-1 if IsPlate else 0)
        or FieldInt(Fields, "has_f548") != 0
        or FieldInt(Fields, "n494") != 1
        or tuple(FieldInt(Entry, "v") for Entry in ReadRows(Fields.get("f498")))
        != (AtomId,)
        or Output is not BossValue.AtomValue
        or AtomId <= 0
        or FeatureId <= 0
        or FieldInt(State, "f12c") != FeatureId
        or FieldInt(State, "f130") != FeatureId
        or any(
            FieldInt(State, Field)
            for Field in ("body_kind", "f144", "f180", "f188", "f1b0")
        )
    ):
        raise ValueError("joined boss requires its own live solid output")
    return AtomId
