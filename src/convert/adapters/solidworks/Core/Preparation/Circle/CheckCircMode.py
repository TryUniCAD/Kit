from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CirclePlan import (
    CirclePlan,
)


# the constructors have offline evidence for these two pairs of support and direction and a receipt still decides publication
def CheckCircMode(PlanValue: CirclePlan) -> None:
    if (PlanValue.AxisValue, PlanValue.PlaneName, PlanValue.IsReversed) not in (
        ("z", "Front Plane", False),
        ("y", "Top Plane", True),
    ):
        raise ValueError("circle preparation is outside the supported blind profiles")
