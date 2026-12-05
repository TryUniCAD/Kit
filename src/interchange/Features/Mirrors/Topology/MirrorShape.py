from dataclasses import dataclass as MakeDataClass


# neutral body ownership and physical boundaries must remain coupled during reflection validation
@MakeDataClass(frozen=True, slots=True)
class MirrorShape:
    Owned: dict[str, frozenset[str]]
    Points: frozenset[tuple[float, float, float]]
    Faces: frozenset[frozenset[tuple[float, float, float]]]
