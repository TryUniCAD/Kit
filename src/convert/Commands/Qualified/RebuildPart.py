from io import BytesIO

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import ReadNativePart, SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from convert.Commands.Qualified.PartDesign import PartDesign
from interchange.document.Models.DocumentModel import CadDocument


# only a fresh native read can recover the scaffold and derived state needed by the ordinary writer
def RebuildPart(
    Document: CadDocument, Locator: str, Epoch: int, Packing: dict[str, object]
) -> CadDocument:
    InputValue = PartDesign(Document, Locator)
    Candidate = PrepareNative(
        InputValue,
        BytesIO(),
        Epoch,
        WriteOptions(values={**Packing, "final_destination": Locator}),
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
