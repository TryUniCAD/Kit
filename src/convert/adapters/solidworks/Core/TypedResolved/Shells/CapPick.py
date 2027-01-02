from dataclasses import dataclass as DataClass


# the removed face keeps its end number beside the boss that made it
@DataClass(frozen=True, slots=True)
class CapPick:
    Producer: int
    ProducerName: str
    EndNumber: int
