from dataclasses import dataclass as DataClass

from interchange.geometry.Models.VectorSpace import SpaceVector


# different named views can reference the same model segment at independent stream offsets
@DataClass(frozen=True, slots=True)
class ModelEdge:
    Offset: int
    Start: SpaceVector
    End: SpaceVector
