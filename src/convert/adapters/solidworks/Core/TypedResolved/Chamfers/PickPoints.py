from typing import TypeAlias

# local points retain both sketch coordinates and the extrusion distance
KLocalPoint: TypeAlias = tuple[float, float, float]

# a sketch side keeps its two ordered local endpoints
KSideLine: TypeAlias = tuple[tuple[float, float], tuple[float, float]]


# a side face is stored as a sketch line and a cap is stored as its extrusion distance
def PickPoints(
    Supports: tuple[KSideLine | float, ...],
    Sides: tuple[KSideLine, ...],
    Depth: float,
) -> tuple[KLocalPoint, KLocalPoint]:
    Primary, Other, *EndFaces = Supports
    CapDepths = [Value for Value in (Primary, Other) if not isinstance(Value, tuple)]
    Lines = [Value for Value in (Primary, Other) if isinstance(Value, tuple)]
    if len(Lines) == 2 and set(EndFaces) == {0.0, Depth}:
        XValue, YValue = SharedCorner(*Lines)
        EdgePoint = (XValue, YValue, Depth / 2)
    elif len(Lines) == 1 and all(isinstance(Value, tuple) for Value in EndFaces):
        for EndFace in EndFaces:
            if isinstance(EndFace, tuple):
                _ = SharedCorner(Lines[0], EndFace)
        EdgePoint = (*SideCenter(Lines[0]), CapDepths[0])
    else:
        raise ValueError("the chamfer faces do not meet in one straight edge")
    if not isinstance(Primary, tuple):
        Centers = tuple(SideCenter(LineValue) for LineValue in Sides)
        return EdgePoint, (
            sum(Point[0] for Point in Centers) / len(Centers),
            sum(Point[1] for Point in Centers) / len(Centers),
            Primary,
        )
    return EdgePoint, (*SideCenter(Primary), Depth / 2)


# adjacent sides must reuse the same stored corner
def SharedCorner(First: KSideLine, Other: KSideLine) -> tuple[float, float]:
    Shared = [Point for Point in First if Point in Other]
    if len(Shared) != 1:
        raise ValueError("the chamfer side faces do not share one corner")
    return Shared[0]


# the middle of a straight side lies inside its face and its cap edge
def SideCenter(LineValue: KSideLine) -> tuple[float, float]:
    (FirstX, FirstY), (OtherX, OtherY) = LineValue
    return (FirstX + OtherX) / 2, (FirstY + OtherY) / 2
