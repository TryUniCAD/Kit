from dataclasses import dataclass as DataClass

from interchange.geometry.Models.VectorPlane import PlaneVector


# a model segment seen end on can legitimately project to a single sheet point
@DataClass(frozen=True, slots=True)
class SheetEdge:
    Start: PlaneVector
    End: PlaneVector
