from hashlib import sha256 as HashBytes
from io import BytesIO

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import ReadNativePart, SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.Joined.PrepareJoined import (
    PrepareJoined,
)
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.PrepareAxis import (
    PrepareAxis,
)
from convert.Commands.Qualified.Joined.JoinProjection import (
    BeforeJoined,
    CurrentJoined,
    JoinProjection,
    JoinStocks,
    KJoinDepths,
)
from convert.Commands.Qualified.Joined.ReadJoinedInput import ReadJoinedInput
from convert.Commands.Qualified.Joined.SetJoinedSizes import (
    ReadJoinBounds,
    SetJoinedSizes,
    SetJoinMetres,
)
from convert.Commands.Qualified.ProjectPartJson import KPartEpoch, KPartLocator
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# matching a digest requires independently emitted bytes and a fresh read of their complete design
def VerifyJoined(Plain: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Options = WriteOptions(values={"final_destination": Locator})
    Prepare = PrepareAxis if len(Plain.feature_timeline) == 3 else PrepareJoined
    Payload = Prepare(Plain, BytesIO(), Epoch, Options).BytesValue
    if HashBytes(Payload).hexdigest() != Plain.source.sha256:
        raise ValueError(
            "the current encoder cannot reproduce the original joined part"
        )
    Label = Plain.source.path
    Original = ReadNativePart(
        SldprtAdapter(),
        SldprtArchive.from_bytes(Payload, Label),
        Payload,
        Label,
        ReadOptions(include_brep=False),
    )
    Restored, ActualPath, ActualEpoch = ReadJoinedInput(Original)
    if (
        ActualPath != Locator
        or ActualEpoch != Epoch
        or ToJson(Restored, IndentSize=None) != ToJson(Plain, IndentSize=None)
    ):
        raise ValueError("joined source differs from its regenerated neutral history")
    return JoinProjection(Restored, Locator, Epoch)


# the edited loops and depths must explain every change including any derived axis extent
def MatchJoined(
    Original: CadDocument, Plain: CadDocument, Document: CadDocument
) -> None:
    Plate, Raised = JoinStocks(Plain)
    Depths = {Entry.ParameterId: Entry.DepthValue for Entry in (Plate, Raised)}
    WithDepths = SetJoinMetres(Original, Depths)
    Expected = SetJoinedSizes(WithDepths, {}, ReadJoinBounds(Plain))
    if ToJson(Expected, IndentSize=None) != ToJson(Document, IndentSize=None):
        raise ValueError(
            "joined edit contains changes outside the editable profiles and depths"
        )


# incoming full reads and previously exported designs must agree with the same original part
def CheckJoinedEdit(Document: CadDocument) -> tuple[CadDocument, CadDocument]:
    Document.assert_valid()
    if KJoinDepths not in Document.metadata:
        Plain, Locator, Epoch = ReadJoinedInput(Document)
        Original = VerifyJoined(Plain, Locator, Epoch)
        return Original, Original
    Plain = CurrentJoined(Document)
    PathValue = Document.metadata[KPartLocator]
    TimeValue = Document.metadata[KPartEpoch]
    if type(PathValue) is not str or type(TimeValue) is not int:
        raise ValueError("joined edit requires its original locator and epoch")
    Before = BeforeJoined(Document, Plain)
    Original = VerifyJoined(Before, PathValue, TimeValue)
    MatchJoined(Original, Plain, Document)
    return Document, Original
