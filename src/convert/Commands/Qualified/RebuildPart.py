from dataclasses import replace as ReplaceValue
from io import BytesIO
from pathlib import PureWindowsPath

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import ReadNativePart, SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# only a fresh native read can recover the scaffold and derived state needed by the ordinary writer
def RebuildPart(Document: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    if len(Document.sketches) != 1:
        raise ValueError("Measured part JSON requires one sketch")
    InputValue = ReplaceValue(
        Document,
        sketches=(ReplaceValue(Document.sketches[0], attributes=FreezeMapping()),),
        metadata=FreezeMapping({"name": PureWindowsPath(Locator).stem}),
    )
    Candidate = PrepareNative(
        InputValue,
        BytesIO(),
        Epoch,
        WriteOptions(values={"final_destination": Locator}),
    )
    Payload = Candidate.BytesValue
    Label = Document.source.path
    return ReadNativePart(
        SldprtAdapter(),
        SldprtArchive.from_bytes(Payload, Label),
        Payload,
        Label,
        ReadOptions(),
    )
