from io import BytesIO

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicOption,
    KQuickOption,
)
from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.adapters.solidworks.Core.Preparation.Revolve.PrepareRevolve import (
    PrepareRevolve,
)
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.RebuildPart import ReadRebuiltPart
from convert.Commands.Qualified.RestorePart import PartOrigin
from convert.Commands.Qualified.Revolutions.RevolveInput import (
    RevDesign,
    RevProjection,
    SetRevAngle,
)
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# an editable angle must reconstruct the original save through one complete compression mode without consulting a source file
def OriginalRev(Baseline: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Design = RevDesign(Baseline)
    for Option in (KClassicOption, KQuickOption):
        Settings = WriteOptions(values={"final_destination": Locator, Option: True})
        Candidate = PrepareRevolve(Design, BytesIO(), Epoch, Settings)
        Source = ReadRebuiltPart(Candidate.BytesValue, Baseline.source.path)
        if Source.source.sha256 == Baseline.source.sha256:
            return RevProjection(Source)
    raise ValueError("Cannot regenerate the original revolution archive")


# restoring the original angle must reproduce every field before the current driver is admitted for another edit
def CheckRevEdit(Document: CadDocument) -> CadDocument:
    try:
        Editable = RevProjection(Document) if IsColdRead(Document) else Document
        Locator, Epoch, Recorded = PartOrigin(Editable)
        Baseline = SetRevAngle(Editable, Recorded)
        Expected = OriginalRev(Baseline, Locator, Epoch)
        if ToJson(Baseline, IndentSize=None) != ToJson(Expected, IndentSize=None):
            raise ValueError("Invalid original revolution projection")
        Current = SetRevAngle(Expected, ReadPartSizes(Editable))
        if ToJson(Current, IndentSize=None) != ToJson(Editable, IndentSize=None):
            raise ValueError("Invalid revolution angle projection")
        return Current
    except (ArithmeticError, IndexError, KeyError, TypeError) as ErrorInfo:
        raise ValueError("Invalid generated revolution edit") from ErrorInfo
