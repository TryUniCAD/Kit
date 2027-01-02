from convert.Commands.Qualified.SlotSketches.BuildSketchSlot import (
    BuildSketchSlot,
)
from convert.Commands.Qualified.SlotSketches.Drivers.ReadSlotSketch import (
    ReadSlotSketch,
)
from convert.Commands.Qualified.SlotSketches.SlotDesigns import (
    CenterArcSlot as CenterArcSlot,
    KSlotDesign,
    SlotKind,
    LineSlot as LineSlot,
    ThreePointSlot as ThreePointSlot,
)
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# only a resolved and internally consistent boundary can be published as a standalone sketch
def SketchSlot(Design: KSlotDesign) -> CadDocument:
    if type(Design) not in (LineSlot, CenterArcSlot, ThreePointSlot):
        raise ValueError(
            "A standalone slot requires a line, center arc or three-point design"
        )
    try:
        Result = BuildSketchSlot(Design)
        Result.assert_valid()
        return Result
    except ArithmeticError as ErrorValue:
        raise ValueError(
            "Slot dimensions exceed the supported numeric range"
        ) from ErrorValue


# reconstructing all history prevents a partial or modified profile from discarding unrelated state on edit
def ReadSketchSlot(Document: CadDocument) -> KSlotDesign:
    if type(Document) is not CadDocument:
        raise ValueError("A Kit standalone slot sketch is required")
    try:
        Design = ReadSlotSketch(Document)
        Expected = SketchSlot(Design)
        if ToJson(Document, IndentSize=None) != ToJson(Expected, IndentSize=None):
            raise ValueError("The sketch differs from its slot drivers")
        return Design
    except (
        ArithmeticError,
        AttributeError,
        IndexError,
        KeyError,
        TypeError,
    ) as ErrorValue:
        raise ValueError("Invalid standalone slot sketch") from ErrorValue


# changing the anchor or arc construction would silently replace the original driving scheme
def EditSketchSlot(Document: CadDocument, Design: KSlotDesign) -> CadDocument:
    Original = ReadSketchSlot(Document)
    Result = SketchSlot(Design)
    if SlotKind(Design) != SlotKind(Original):
        raise ValueError("An edit must retain the slot construction mode")
    return Result
