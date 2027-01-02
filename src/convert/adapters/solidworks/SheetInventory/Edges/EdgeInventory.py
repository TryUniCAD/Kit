from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.Edges.ViewEdges import ViewEdges
from convert.adapters.solidworks.SheetInventory.SheetInventory import SheetInventory


# named model segments do not require assigning any of the anonymous display records
@DataClass(frozen=True, slots=True)
class EdgeInventory:
    Inventory: SheetInventory
    Views: tuple[ViewEdges, ...]
