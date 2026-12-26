from dataclasses import dataclass as DataClass


# the selected edge and its distance face keep model points beside the producing boss
@DataClass(frozen=True, slots=True)
class EdgePicks:
    Producer: int
    ProducerName: str
    EdgePoint: tuple[float, float, float]
    FacePoint: tuple[float, float, float]
