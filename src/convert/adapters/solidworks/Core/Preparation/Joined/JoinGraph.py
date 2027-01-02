from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Preparation.StockCut.StockBossGraph import (
    StockBossGraph,
)


# the headers and resolved archive must share both producers and their actual allocated identities
@DataClass(frozen=True, slots=True)
class JoinGraph:
    SystemValue: PartSystem
    BossValues: tuple[StockBossGraph, StockBossGraph]
    Allocator: PersistentIds

    # each sketch must precede its own boss and the consumed plate must precede the join
    @property
    def RootValues(self) -> tuple[ArchiveNode, ...]:
        Plate, Raised = self.BossValues
        return (
            *self.SystemValue.FeatureValues,
            Plate.ProfileValue.ProfileValue,
            Plate.FeatureValue,
            Raised.ProfileValue.ProfileValue,
            Raised.FeatureValue,
        )
