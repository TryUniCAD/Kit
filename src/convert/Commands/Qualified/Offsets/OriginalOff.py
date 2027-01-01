from io import BytesIO

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicOption,
    KQuickOption,
)
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PrepareOffPart import (
    PrepareOffPart,
)
from convert.Commands.Qualified.Offsets.OffsetInput import NativeOffInput
from convert.Commands.Qualified.Offsets.OffProjection import OffProjection
from convert.Commands.Qualified.RebuildPart import ReadRebuiltPart
from interchange.document.Models.DocumentModel import CadDocument


# an editable translated plane must regenerate the exact original assembly of streams under one compression mode
def OriginalOff(Baseline: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Design = NativeOffInput(Baseline)
    for Option in (KClassicOption, KQuickOption):
        Settings = WriteOptions(values={"final_destination": Locator, Option: True})
        Candidate = PrepareOffPart(Design, BytesIO(), Epoch, Settings)
        Source = ReadRebuiltPart(Candidate.BytesValue, Baseline.source.path)
        if Source.source.sha256 == Baseline.source.sha256:
            return OffProjection(Source)
    raise ValueError("Cannot regenerate the original offset archive")
