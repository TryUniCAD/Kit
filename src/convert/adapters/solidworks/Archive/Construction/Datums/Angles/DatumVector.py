from typing import TypeAlias

# datum vectors retain model metre components in principal order
KDatumVector: TypeAlias = tuple[float, float, float]


# signed offsets retain one direct expression for every stored coordinate
def DatumOffset(
    Origin: KDatumVector, Vector: KDatumVector, Distance: float
) -> KDatumVector:
    return (
        Origin[0] + Vector[0] * Distance,
        Origin[1] + Vector[1] * Distance,
        Origin[2] + Vector[2] * Distance,
    )


# independent point records must keep distinct mutable field mappings
def DatumPoint(Vector: KDatumVector) -> dict[str, float]:
    return {"x": Vector[0], "y": Vector[1], "z": Vector[2]}
