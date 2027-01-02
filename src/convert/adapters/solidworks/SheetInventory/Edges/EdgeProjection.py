from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.Edges.EdgeBlock import EdgeBlock
from convert.adapters.solidworks.SheetInventory.Edges.SheetEdge import SheetEdge
from convert.adapters.solidworks.SheetInventory.Orientation.OrientedView import (
    OrientedView,
)


# retaining the original segment order allows exact correspondence across the model and sheet frames
@DataClass(frozen=True, slots=True)
class EdgeProjection:
    View: OrientedView
    Model: EdgeBlock
    Segments: tuple[SheetEdge, ...]
