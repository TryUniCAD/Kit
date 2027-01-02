from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot,
    KSlotDesign,
    LineSlot,
)
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Records.RecordParameter import Parameter, ParameterValue


# typed units distinguish the editable coordinates from angular sweeps and the two straight slot modes
def SlotDriver(Label: str, Number: float | str) -> Parameter:
    if isinstance(Number, str):
        Value = ParameterValue(Number, ValueKind.KString)
    elif Label in ("Heading", "StartAngle", "Sweep"):
        Value = ParameterValue(Number, ValueKind.KAngle, "rad")
    else:
        Value = ParameterValue(Number, ValueKind.KLength, "mm")
    return Parameter(
        f"slot/parameter/{Label}",
        Label,
        Value,
        ParameterRole.KDriving,
        owner_id="slot/sketch",
    )


# retaining all three original points prevents a fitted arc from replacing the construction history
def SketchDrivers(Design: KSlotDesign) -> tuple[Parameter, ...]:
    Width = SlotDriver("Width", Design.Width)
    if isinstance(Design, LineSlot):
        return (
            SlotDriver("AnchorX", Design.Anchor.x),
            SlotDriver("AnchorY", Design.Anchor.y),
            SlotDriver("AnchorMode", Design.AnchorMode),
            Width,
            SlotDriver("Length", Design.Length),
            SlotDriver("LengthMode", Design.LengthMode),
            SlotDriver("Heading", Design.Heading),
        )
    if isinstance(Design, CenterArcSlot):
        return (
            SlotDriver("CenterX", Design.Center.x),
            SlotDriver("CenterY", Design.Center.y),
            SlotDriver("Radius", Design.Radius),
            SlotDriver("StartAngle", Design.StartAngle),
            SlotDriver("Sweep", Design.Sweep),
            Width,
        )
    return (
        SlotDriver("StartX", Design.Start.x),
        SlotDriver("StartY", Design.Start.y),
        SlotDriver("ThroughX", Design.Through.x),
        SlotDriver("ThroughY", Design.Through.y),
        SlotDriver("FinishX", Design.Finish.x),
        SlotDriver("FinishY", Design.Finish.y),
        Width,
    )
