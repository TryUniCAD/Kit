from convert.Commands.Qualified.Slots.BuildSlotDoc import BuildSlotDoc
from convert.Commands.Qualified.Slots.ReadSlotInputs import ReadSlotInputs
from convert.Commands.Qualified.Slots.StraightSlot import StraightSlot
from convert.api.PreviewSlot import PreviewSlot
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# both document modes retain the same editable drivers and derive their measures from the same analytic solid
def SlotDocument(Design: StraightSlot, *, IncludeBrep: bool = True) -> CadDocument:
    if type(IncludeBrep) is not bool:
        raise ValueError("The slot geometry option must be a boolean")
    Result = BuildSlotDoc(PreviewSlot(Design), IncludeBrep)
    Result.assert_valid()
    return Result


# complete regeneration prevents a stale curve or unrelated feature from being discarded during a slot edit
def ReadSlotDesign(Document: CadDocument) -> StraightSlot:
    if type(Document) is not CadDocument:
        raise ValueError("A Kit straight slot document is required")
    try:
        Design = ReadSlotInputs(Document)
        Expected = SlotDocument(Design, IncludeBrep=Document.brep is not None)
        if ToJson(Document, IndentSize=None) != ToJson(Expected, IndentSize=None):
            raise ValueError("The document differs from its straight slot drivers")
        return Design
    except (
        ArithmeticError,
        AttributeError,
        IndexError,
        KeyError,
        TypeError,
    ) as ErrorValue:
        raise ValueError("Invalid straight slot document") from ErrorValue


# replacement must preserve the input projection and require a complete matching source before changing any driver
def EditSlot(Document: CadDocument, Design: StraightSlot) -> CadDocument:
    _ = ReadSlotDesign(Document)
    return SlotDocument(Design, IncludeBrep=Document.brep is not None)
