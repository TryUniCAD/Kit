from dataclasses import replace as ReplaceValue
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.RevolvePlan import (
    RevolvePlan,
)
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdRectangle import (
    KCacheStation,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Revolution.RevolveSolid import (
    RevolveSolid,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.SweepSolid import (
    HasPartStamp,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.ProveRevolve import (
    ProveRevolve,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# a real cached partition must retain the existing kernel route even when its history has a single angular boss
def IsPrincipal(Model: NativeModel, Archive: SldprtArchive) -> bool:
    return (
        Model.active_configuration_id == 0
        and len(Model.operations) == len(Model.sketches) == 1
        and Model.operations[0].kind == "revolve_join"
        and not any(KCacheStation.fullmatch(Record.name) for Record in Archive.records)
        and HasPartStamp(Archive)
    )


# only an explicit partial read may retain a provisional sketch when the selected datum cannot be proven
def ReadPrincipal(
    Document: CadDocument, Archive: SldprtArchive, Settings: ReadOptions
) -> CadDocument:
    try:
        Bound, PlanValue = ProveRevolve(Document, Archive)
        if not Settings.include_brep:
            return Bound
        return WithRevSolid(Bound, PlanValue)
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Settings.strict:
            raise SldprtFormatError(
                "Generated revolution has no proven design or solid"
            ) from ErrorInfo
        return Document


# initial reads and driving angle edits must attach the same validated boundary and world centroid
def WithRevSolid(Bound: CadDocument, PlanValue: RevolvePlan) -> CadDocument:
    (BodyValue,) = Bound.bodies
    Model, Summary, Centre = RevolveSolid(PlanValue, BodyValue.id)
    if Model.validate(frozenset((BodyValue.id,))):
        raise ValueError("invalid generated revolution solid")
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    Result = ReplaceValue(BodyValue, topology=Summary, attributes=Attributes)
    return ReplaceValue(Bound, bodies=(Result,), brep=Model)
