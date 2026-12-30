from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.registry.CheckWriteInput import CheckWriteInput
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.Writing.Measured.ReadPartMeas import ReadPartMeas
from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter
from convert.Commands.Qualified.SetPartDepth import SetPartDepth
from convert.Commands.Qualified.ProjectPartJson import (
    KPartDepth,
    KPartEpoch,
    KPartLocator,
    ProjectPartJson,
)
from convert.Commands.Qualified.RebuildPart import RebuildPart
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument


# entire projection equality prevents extra state or forged source identity from disappearing into a valid measured shape
def RestorePart(
    Document: CadDocument, FinalPath: str, Values: dict[str, object]
) -> CadDocument:
    CheckWriteInput(Document, SldprtWriter())
    Locator = Document.metadata.get(KPartLocator)
    Epoch = Document.metadata.get(KPartEpoch)
    Depth = Document.metadata.get(KPartDepth)
    if type(Locator) is not str or type(Epoch) is not int or type(Depth) is not float:
        raise ValueError(
            "Measured part JSON lacks its original locator, epoch or depth"
        )
    _ = RequirePartPath(Locator, Epoch)
    WrittenAt, _ = ReadPartMeas(WriteOptions(values=Values))
    Baseline = SetPartDepth(Document, Depth)
    Original = RebuildPart(Baseline, Locator, Epoch)
    Expected = ProjectPartJson(Original, Locator, Epoch)
    if ToJson(Baseline, IndentSize=None) != ToJson(Expected, IndentSize=None):
        raise ValueError("Measured part JSON differs from its regenerated source")
    if Document.parameters[0].value.value == Depth:
        return Original
    Edited = RebuildPart(Document, FinalPath, WrittenAt)
    Changed = ProjectPartJson(Edited, FinalPath, WrittenAt)
    Expected = ReplaceValue(
        Document,
        source=ReplaceValue(Document.source, sha256=Edited.source.sha256),
        metadata={
            **Document.metadata,
            "name": PureWindowsPath(FinalPath).stem,
            KPartLocator: FinalPath,
            KPartEpoch: WrittenAt,
            KPartDepth: Document.parameters[0].value.value,
        },
    )
    if ToJson(Changed, IndentSize=None) != ToJson(Expected, IndentSize=None):
        raise ValueError("Measured part JSON depth edit does not round trip exactly")
    return Edited
