from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Configuration.SetCfgStampMut import (
    SetCfgStampMut,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartBaseMut import (
    MakePartBaseMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.Preparation.Joined.BindJoinBodyMut import (
    BindJoinBodyMut,
)
from convert.adapters.solidworks.Core.Preparation.Joined.JoinGraph import JoinGraph
from convert.adapters.solidworks.Core.Preparation.StockCut.MakeStockBoss import (
    MakeStockBoss,
)


# the joined solid needs two independent depth drivers and one continuous history of managed results
def MakeJoinGraph(
    SettingsValue: PartBuildInput, Plate: ThroughStock, Raised: ThroughStock
) -> JoinGraph:
    Allocator = PersistentIds()
    SystemValue = MakePartBaseMut(SettingsValue, Plate, Allocator)
    RootValue = SystemValue.RootValue
    Manager = RootValue.FieldsValue.get("fd88")
    if not isinstance(Manager, dict):
        raise ValueError("joined bosses require the part atom manager")
    ManagerValue = CastValue(dict[str, object], Manager)
    if (
        ManagerValue.get("n6c") != 0
        or ManagerValue.get("atoms") not in ([], ())
        or ManagerValue.get("fa8") != 0
    ):
        raise ValueError("joined bosses require an empty part atom manager")
    BaseValue = MakeStockBoss(
        SystemValue, SettingsValue, Plate, Allocator, ManagerValue, False
    )
    JoinValue = MakeStockBoss(
        SystemValue, SettingsValue, Raised, Allocator, ManagerValue, True
    )
    _ = BindJoinBodyMut(RootValue, BaseValue, JoinValue)
    SetCfgStampMut(SystemValue.ConfigValues[0], Allocator)
    return JoinGraph(SystemValue, (BaseValue, JoinValue), Allocator)
