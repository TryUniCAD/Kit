from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CirclePlan import (
    CirclePlan,
)


# the retained native receipt covers forward front plane bosses with either radial driver
def CheckCircMode(PlanValue: CirclePlan) -> None:
    if (
        PlanValue.AxisValue != "z"
        or PlanValue.PlaneName != "Front Plane"
        or PlanValue.IsReversed
    ):
        raise ValueError("circle preparation is outside the measured blind profiles")
