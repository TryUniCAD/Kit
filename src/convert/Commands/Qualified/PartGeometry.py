from dataclasses import dataclass as DataClass, replace as ReplaceValue
from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.ProjectRevolve import (
    ProjectRevolve,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.ReadOffset import (
    WithOffSolid,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.ReadPrincipal import (
    WithRevSolid,
)

from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicOption,
    KQuickOption,
)
from convert.adapters.solidworks.Core.Preparation.PlanNative import PlanNative
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.BossSolid import PlanSolid
from convert.Commands.Qualified.Pockets.PocketInput import HasPocket
from convert.Commands.Qualified.Pockets.CheckPocketEdit import CheckPocketEdit
from convert.Commands.Qualified.Pockets.PocketPreview import PocketPreview
from convert.Commands.Qualified.Capsules.CapInput import HasCapsule
from convert.Commands.Qualified.Capsules.CapPreview import CapPreview
from convert.Commands.Qualified.Capsules.CheckCapEdit import CheckCapEdit
from convert.Commands.Qualified.ChamferEdit import KFaceSwap
from convert.Commands.Qualified.Conics.ReadProfile import KOriginalProfile
from convert.Commands.Qualified.Offsets.CheckOffEdit import CheckOffEdit
from convert.Commands.Qualified.Offsets.OffsetInput import HasOffset, OffDesign
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import ProjectPartJson
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.RebuildPart import RebuildPart
from convert.Commands.Qualified.RestorePart import CheckedSource, PartOrigin
from convert.Commands.Qualified.Revolutions.CheckRevEdit import CheckRevEdit
from convert.Commands.Qualified.Revolutions.RevolveInput import HasRevolve, RevDesign
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Behavior.DocumentIo import ToJson
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureBody import DesignBody


# a preview must never carry an archive or the publication status of a previously measured design
@DataClass(frozen=True, slots=True)
class PartGeometry:
    Model: BrepModel
    Bodies: tuple[DesignBody, ...]


# both portable encoders can identify an original archive while the complete projection guards fields outside the digest
def PreviewDesign(Document: CadDocument) -> CadDocument:
    if HasPocket(Document):
        return CheckPocketEdit(Document)
    if HasCapsule(Document):
        return CheckCapEdit(Document)
    if HasOffset(Document):
        return OffDesign(CheckOffEdit(Document))
    if HasRevolve(Document):
        return RevDesign(CheckRevEdit(Document))
    Locator, Epoch, Recorded = PartOrigin(Document)
    Baseline = CheckedSource(Document, Recorded)
    for Option in (KClassicOption, KQuickOption):
        Source = RebuildPart(Baseline, Locator, Epoch, {Option: True})
        if Source.source.sha256 == Baseline.source.sha256:
            break
    else:
        raise ValueError("Part preview cannot reproduce the original archive")
    Expected = ProjectPartJson(Source, Locator, Epoch)
    if ToJson(Baseline, IndentSize=None) != ToJson(Expected, IndentSize=None):
        raise ValueError("Part preview differs from the original projection")
    Sizes = ReadPartSizes(Document)
    if Sizes.keys() == Recorded.keys() and {KFaceSwap, KOriginalProfile}.isdisjoint(
        Document.metadata
    ):
        Changed = SetPartSizes(Expected, Sizes)
        if ToJson(Changed, IndentSize=None) != ToJson(Document, IndentSize=None):
            raise ValueError("Part preview has inconsistent driver changes")
    return PartDesign(Document, Locator)


# the rebuilt boundary must retain the owning features and the original construction order
def PartSolids(Design: CadDocument) -> PartGeometry:
    if HasPocket(Design):
        Result = PocketPreview(Design)
    elif HasCapsule(Design):
        Result = CapPreview(Design)
    elif HasOffset(Design):
        Result = WithOffSolid(Design, Design)
    elif HasRevolve(Design):
        Result = WithRevSolid(Design, ProjectRevolve(Design))
    else:
        Result = PlanPartSolid(Design)
    if Result.brep is None:
        raise ValueError("Missing generated part geometry")
    Solids = {BodyValue.id: BodyValue for BodyValue in Result.bodies}
    Bodies = tuple(Solids[BodyValue.id] for BodyValue in Design.bodies)
    if len(Solids) != len(Bodies) or any(
        Source.final_feature_id != Solid.final_feature_id
        for Source, Solid in zip(Design.bodies, Bodies, strict=True)
    ):
        raise ValueError("Part preview lost the original body ownership")
    return PartGeometry(Result.brep, Bodies)


# the selected stock must precede the tool in the geometry plan regardless of its original construction order
def PlanPartSolid(Design: CadDocument) -> CadDocument:
    PlanValue = PlanNative(Design)
    Ordered = Design
    if isinstance(PlanValue, TwoStockPlan):
        Owners = {BodyValue.id: BodyValue for BodyValue in Design.bodies}
        Ordered = ReplaceValue(
            Design,
            bodies=(
                Owners[PlanValue.ResultBodyId],
                Owners[PlanValue.StockValues[1].BodyId],
            ),
        )
    return PlanSolid(Ordered, Design, PlanValue)
