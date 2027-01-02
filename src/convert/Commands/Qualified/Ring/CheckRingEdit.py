from hashlib import sha256 as HashBytes
from io import BytesIO

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import ReadNativePart, SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.Ring.PrepareRing import PrepareRing
from convert.Commands.Qualified.ProjectPartJson import KPartEpoch, KPartLocator
from convert.Commands.Qualified.Ring.ReadRingInput import ReadRingInput
from convert.Commands.Qualified.Ring.RingProjection import (
    BeforeRing,
    CurrentRing,
    KRingLengths,
    RingLengths,
    RingProjection,
)
from convert.Commands.Qualified.Ring.SetRingSizes import SetRingSizes
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# regenerating the source file binds its independently read owners and its physical digest to the editable input
def VerifyRing(Plain: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Options = WriteOptions(values={"final_destination": Locator})
    Payload = PrepareRing(
        Plain, BytesIO(), Epoch, Options, MergeRequest=True
    ).BytesValue
    if HashBytes(Payload).hexdigest() != Plain.source.sha256:
        raise ValueError("the current encoder cannot reproduce the original ring")
    Label = Plain.source.path
    Original = ReadNativePart(
        SldprtAdapter(),
        SldprtArchive.from_bytes(Payload, Label),
        Payload,
        Label,
        ReadOptions(include_brep=False),
    )
    Restored, ActualPath, ActualEpoch = ReadRingInput(Original)
    if (
        ActualPath != Locator
        or ActualEpoch != Epoch
        or ToJson(Restored, IndentSize=None) != ToJson(Plain, IndentSize=None)
    ):
        raise ValueError("ring source differs from its regenerated neutral history")
    return RingProjection(Restored, Locator, Epoch)


# a projected edit must be recoverable from the exact original ring by changing only the three lengths
def CheckRingEdit(Document: CadDocument) -> tuple[CadDocument, CadDocument]:
    Document.assert_valid()
    if KRingLengths not in Document.metadata:
        Plain, Locator, Epoch = ReadRingInput(Document)
        Original = VerifyRing(Plain, Locator, Epoch)
        return Original, Original
    Plain = CurrentRing(Document)
    PathValue = Document.metadata[KPartLocator]
    TimeValue = Document.metadata[KPartEpoch]
    if type(PathValue) is not str or type(TimeValue) is not int:
        raise ValueError("ring edit requires its original locator and epoch")
    Before = BeforeRing(Document, Plain)
    Original = VerifyRing(Before, PathValue, TimeValue)
    Expected = SetRingSizes(Original, RingLengths(Plain))
    if ToJson(Expected, IndentSize=None) != ToJson(Document, IndentSize=None):
        raise ValueError("ring edit contains changes outside the three length drivers")
    return Document, Original
