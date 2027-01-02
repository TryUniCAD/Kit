from hashlib import sha256 as CalcSha
from io import BytesIO

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicOption,
    KQuickOption,
)
from convert.adapters.solidworks.Core.Preparation.Capsules.PrepareCapsule import (
    PrepareCapsule,
)
from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.Commands.Qualified.Capsules.CapProjection import CapProjection
from convert.Commands.Qualified.Capsules.NativeCapInput import NativeCapInput
from convert.Commands.Qualified.Capsules.SetCapDepth import SetCapDepth
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.RebuildPart import ReadRebuiltPart
from convert.Commands.Qualified.RestorePart import PartOrigin
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# an editable mixed sketch needs a fresh matching archive from the original point and depth owners
def OriginalCap(Baseline: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Design = NativeCapInput(Baseline, Locator)
    for Option in (KClassicOption, KQuickOption):
        Settings = WriteOptions(values={"final_destination": Locator, Option: True})
        Candidate = PrepareCapsule(Design, BytesIO(), Epoch, Settings)
        if CalcSha(Candidate.BytesValue).hexdigest() == Baseline.source.sha256:
            Source = ReadRebuiltPart(Candidate.BytesValue, Baseline.source.path)
            return CapProjection(Source)
    raise ValueError("Cannot regenerate the original capsule from the design")


# exact baseline and current comparisons also reject changed joins and stale derived data outside the depth edit
def CheckCapEdit(Document: CadDocument) -> CadDocument:
    try:
        Editable = CapProjection(Document) if IsColdRead(Document) else Document
        Locator, Epoch, Recorded = PartOrigin(Editable)
        Baseline = SetCapDepth(Editable, Recorded)
        Expected = OriginalCap(Baseline, Locator, Epoch)
        if ToJson(Baseline, IndentSize=None) != ToJson(Expected, IndentSize=None):
            raise ValueError("Invalid original capsule projection")
        Current = SetCapDepth(Expected, ReadPartSizes(Editable))
        if ToJson(Current, IndentSize=None) != ToJson(Editable, IndentSize=None):
            raise ValueError("Invalid capsule depth projection")
        return Current
    except (ArithmeticError, IndexError, KeyError, TypeError) as ErrorInfo:
        raise ValueError("Invalid generated capsule edit") from ErrorInfo
