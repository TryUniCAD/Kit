from convert.Commands.Qualified.Slots.StraightSlot import StraightSlot
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Records.RecordParameter import Parameter, ParameterValue


# preserving the authored length mode keeps width edits independent of the derived axis or span
def SlotDrivers(Design: StraightSlot) -> tuple[Parameter, ...]:
    SketchValues = (
        ("StartX", ParameterValue(Design.StartCenter.x, ValueKind.KLength, "mm")),
        ("StartY", ParameterValue(Design.StartCenter.y, ValueKind.KLength, "mm")),
        ("Width", ParameterValue(Design.Width, ValueKind.KLength, "mm")),
        ("Length", ParameterValue(Design.Length, ValueKind.KLength, "mm")),
        ("Heading", ParameterValue(Design.Heading, ValueKind.KAngle, "rad")),
        ("LengthMode", ParameterValue(Design.LengthMode, ValueKind.KString)),
    )
    Drivers = tuple(
        Parameter(
            f"slot/parameter/{Label}",
            Label,
            Value,
            ParameterRole.KDriving,
            owner_id="slot/sketch",
        )
        for Label, Value in SketchValues
    )
    Depth = Parameter(
        "slot/parameter/D1",
        "D1",
        ParameterValue(Design.Depth, ValueKind.KLength, "mm"),
        ParameterRole.KDriving,
        owner_id="slot/boss",
    )
    return (*Drivers, Depth)
