from dataclasses import dataclass as DataClass


# a sweep names its section sketch and its path sketch by their saved feature numbers
@DataClass(frozen=True, slots=True)
class SweepLinks:
    SectionId: int
    PathId: int
    MakesFirstBody: bool
