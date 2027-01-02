from dataclasses import replace as ReplaceValue
from io import BytesIO
from pathlib import PureWindowsPath

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Classic.PartCompression import KClassicOption
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import ReadNativePart, SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# only a fresh native read can recover the scaffold and derived state needed by the ordinary writer
def RebuildPart(
    Document: CadDocument, Locator: str, Epoch: int, UseClassic: bool = False
) -> CadDocument:
    InputValue = ReplaceValue(
        Document,
        sketches=tuple(
            ReplaceValue(Profile, attributes=FreezeMapping())
            for Profile in Document.sketches
        ),
        metadata=FreezeMapping({"name": PureWindowsPath(Locator).stem}),
    )
    Candidate = PrepareNative(
        InputValue,
        BytesIO(),
        Epoch,
        WriteOptions(values={"final_destination": Locator, KClassicOption: UseClassic}),
    )
    Payload = Candidate.BytesValue
    Label = Document.source.path
    return ReadNativePart(
        SldprtAdapter(),
        SldprtArchive.from_bytes(Payload, Label),
        Payload,
        Label,
        ReadOptions(include_brep=False),
    )
