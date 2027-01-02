# a round tool leaves one connected solid only inside the outline or across one side
def HasOneRemnant(
    LowPoint: tuple[float, float],
    HighPoint: tuple[float, float],
    CenterValue: tuple[float, float],
    RadiusValue: float,
) -> bool:
    Crossed = tuple(
        Distance
        for LowValue, HighValue, Center in zip(
            LowPoint, HighPoint, CenterValue, strict=True
        )
        for Distance in (Center - LowValue, HighValue - Center)
        if Distance <= RadiusValue
    )
    return len(Crossed) <= 1 and all(
        abs(Distance) < RadiusValue for Distance in Crossed
    )
