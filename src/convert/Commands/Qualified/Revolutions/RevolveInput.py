from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcSha
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.ProjectRevolve import (
    ProjectRevolve,
)
from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from convert.adapters.solidworks.Core.Preparation.Readback.CheckColdRead import (
    CheckColdRead,
)
from convert.adapters.solidworks.Core.Preparation.Revolve.Readback.ReadRevInput import (
    ReadRevInput,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import (
    BossIdentity,
)
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import KPartLocator, PartProjection
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureAngleRev import AngularRevolve


# angular drivers reference the selected axis without repeating a length in the feature or profile
def HasRevolve(Document: CadDocument) -> bool:
    return any(
        isinstance(Entry.definition, AngularRevolve)
        for Entry in Document.feature_timeline
    )


# the construction model has no archive metadata or output capability declarations
def RevDesign(Document: CadDocument) -> CadDocument:
    Locator = Document.metadata.get(KPartLocator)
    if type(Locator) is not str:
        raise ValueError("Missing original revolution destination")
    return ReplaceValue(PartDesign(Document, Locator), capabilities=frozenset())


# a previously bound read can become editable only after reproducing the entire retained source projection
def RevProjection(Document: CadDocument) -> CadDocument:
    Payload = Document.metadata.get(KSourceBytesKey)
    if (
        type(Payload) is not bytes
        or CalcSha(Payload).hexdigest() != Document.source.sha256
    ):
        raise ValueError("Revolution edits need the complete original part")
    CheckColdRead(Document, Payload)
    Locator, Epoch = BossIdentity(
        SldprtArchive.from_bytes(Payload, Document.source.path)
    )
    Plain = ReadRevInput(Document, PureWindowsPath(Locator).stem)
    return PartProjection(Document, Plain, Locator, Epoch)


# the selected line and its world frame remain fixed while the linked parameter changes the swept sector
def SetRevAngle(Document: CadDocument, Changes: Mapping[str, float]) -> CadDocument:
    (Driver,) = Document.parameters
    if set(Changes) != {Driver.id}:
        raise ValueError("Select the sole revolution parameter")
    AngleValue = ReadStyleNum(Changes[Driver.id], "revolution angle")
    Changed = ReplaceValue(Driver, value=ReplaceValue(Driver.value, value=AngleValue))
    Result = ReplaceValue(Document, parameters=(Changed,))
    Result.assert_valid()
    _ = ProjectRevolve(RevDesign(Result))
    return Result
