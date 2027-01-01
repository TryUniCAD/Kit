from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath
from typing import cast as CastValue

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicOption,
    KQuickOption,
)
from convert.adapters.registry.CheckWriteInput import CheckWriteInput
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.Writing.Measured.ReadMeasInput import (
    ReadMeasInput,
)
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.Commands.Qualified.ChamferEdit import KFaceSwap
from convert.Commands.Qualified.Conics.ReadProfile import KOriginalProfile
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from convert.Commands.Qualified.PartBaseline import PartBaseline
from convert.Commands.Qualified.ProjectPartJson import (
    KPartSizes,
    KPartEpoch,
    KPartLocator,
    ProjectPartJson,
)
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.RebuildPart import RebuildPart
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# read only inspection and measured publication must agree on which original save and dimensions to regenerate
def PartOrigin(Document: CadDocument) -> tuple[str, int, Mapping[str, float]]:
    CheckWriteInput(Document, SldprtWriter())
    Locator = Document.metadata.get(KPartLocator)
    Epoch = Document.metadata.get(KPartEpoch)
    Recorded = Document.metadata.get(KPartSizes)
    if (
        type(Locator) is not str
        or type(Epoch) is not int
        or not isinstance(Recorded, Mapping)
    ):
        raise ValueError(
            "Measured part JSON lacks its original locator, epoch or sizes"
        )
    _ = RequirePartPath(Locator, Epoch)
    return Locator, Epoch, CastValue(Mapping[str, float], Recorded)


# stale dependent values cannot be discarded while reconstructing the original state from a changed model
def CheckedSource(Document: CadDocument, Recorded: Mapping[str, float]) -> CadDocument:
    Sizes = ReadPartSizes(Document)
    Settled = SetPartSizes(Document, Sizes)
    if ToJson(Settled, IndentSize=None) != ToJson(Document, IndentSize=None):
        raise ValueError("Measured part JSON has a stale derived dimension")
    return PartBaseline(Document, Recorded)


# entire projection equality prevents extra state or forged source identity from disappearing into a valid measured shape
def RestorePart(
    Document: CadDocument, FinalPath: str, Values: dict[str, object]
) -> CadDocument:
    Locator, Epoch, Recorded = PartOrigin(Document)
    WrittenAt, _ = ReadMeasInput(WriteOptions(values=Values))
    Baseline = CheckedSource(Document, Recorded)
    Sizes = ReadPartSizes(Document)
    Packing = {
        Option: Values[Option]
        for Option in (KClassicOption, KQuickOption)
        if Option in Values
    }
    Original = RebuildPart(Baseline, Locator, Epoch, Packing)
    Expected = ProjectPartJson(Original, Locator, Epoch)
    if ToJson(Baseline, IndentSize=None) != ToJson(Expected, IndentSize=None):
        raise ValueError("Measured part JSON differs from its regenerated source")
    History = {KFaceSwap, KOriginalProfile}
    if Sizes == Recorded and History.isdisjoint(Document.metadata):
        return Original
    Edited = RebuildPart(Document, FinalPath, WrittenAt, Packing)
    Changed = ProjectPartJson(Edited, FinalPath, WrittenAt)
    Expected = ReplaceValue(
        Document,
        source=ReplaceValue(Document.source, sha256=Edited.source.sha256),
        metadata={
            **{
                FieldName: Value
                for FieldName, Value in Document.metadata.items()
                if FieldName not in History
            },
            "name": PureWindowsPath(FinalPath).stem,
            KPartLocator: FinalPath,
            KPartEpoch: WrittenAt,
            KPartSizes: Sizes,
        },
    )
    if ToJson(Changed, IndentSize=None) != ToJson(Expected, IndentSize=None):
        raise ValueError("Measured part JSON size edit does not round trip exactly")
    return Edited
