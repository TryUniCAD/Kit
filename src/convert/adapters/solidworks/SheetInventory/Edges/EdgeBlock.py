from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.SheetInventory.Edges.ModelEdge import ModelEdge


# the trailing view name binds a complete block independently of keyword and display order
@DataClass(frozen=True, slots=True)
class EdgeBlock:
    NameValue: str
    ModelName: str
    NameOffset: int
    CountOffset: int
    Edges: tuple[ModelEdge, ...]
