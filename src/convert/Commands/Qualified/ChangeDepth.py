from dataclasses import replace as ReplaceValue

from convert.Commands.Qualified.IsDepthLinked import IsDepthLinked
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumDocument import Capability
from interchange.Enums.EnumValues import ParameterRole
from interchange.Records.RecordParameter import Expression


# changing the dependency must update the boss length while preserving the original dimensions for later regeneration
def ChangeDepth(Document: CadDocument, Linked: bool) -> CadDocument:
    if IsDepthLinked(Document) == Linked:
        raise ValueError("Depth already has the requested driving mode")
    Profile = Document.sketches[0]
    WidthId = Profile.parameter_ids[0]
    (DepthId,) = Document.feature_timeline[0].parameter_ids
    Relation = (
        Expression(f'"D1@{Profile.name}" / 2', (WidthId,), "solidworks")
        if Linked
        else None
    )
    Drivers = tuple(
        (
            ReplaceValue(
                Driver,
                role=ParameterRole.KDerived if Linked else ParameterRole.KDriving,
                expression=Relation,
            )
            if Driver.id == DepthId
            else Driver
        )
        for Driver in Document.parameters
    )
    Updated = ReplaceValue(
        Document,
        parameters=Drivers,
        capabilities=Document.capabilities ^ {Capability.KExpressions},
    )
    Edited = SetPartSizes(Updated, ReadPartSizes(Updated))
    if IsDepthLinked(Edited) != Linked:
        raise ValueError("The edited rectangle lost its depth dependency")
    return Edited
