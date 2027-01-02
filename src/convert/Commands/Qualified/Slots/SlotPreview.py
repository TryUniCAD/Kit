from dataclasses import dataclass as DataClass

from convert.Commands.Qualified.Slots.StraightSlot import StraightSlot
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# a preview retains the actual drivers alongside the derived sketch and solid for repeatable edits
@DataClass(frozen=True, slots=True)
class SlotPreview:
    Design: StraightSlot
    Profile: Sketch
    Model: BrepModel
    Topology: TopologyCounts
    Centroid: SpaceVector
    CenterSpacing: float
    OverallLength: float
    Radius: float
    EndCenter: PlaneVector
