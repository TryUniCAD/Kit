from dataclasses import dataclass as DataClass


# a saved circular pattern keeps its count and centre apart from the copies it made
@DataClass(frozen=True, slots=True)
class SketchPattern:
    RelationType: int
    Count: int
    CentreMarker: int
