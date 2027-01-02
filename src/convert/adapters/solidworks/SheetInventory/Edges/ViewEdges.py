from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.Edges.EdgeBlock import EdgeBlock
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView


# the vertex buffer names the view directly even when several views share the same model
@DataClass(frozen=True, slots=True)
class ViewEdges:
    Owner: LinkedView
    Block: EdgeBlock
