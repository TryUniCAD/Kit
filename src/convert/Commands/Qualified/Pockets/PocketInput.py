from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.PocketPlan import (
    PocketPlan,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.ProjectPocket import (
    ProjectPocket,
)
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature

# exact baseline dimensions in metres survive conversion to editable millimetres and back
KPocketMetres = "solidworks.pocket_dimensions_m"


# stripping the baseline cannot redirect a pocket into the less specific size editor
def HasPocket(Document: CadDocument) -> bool:
    if KPocketMetres in Document.metadata:
        return True
    Operations = tuple(
        Entry
        for Entry in Document.feature_timeline
        if isinstance(Entry.definition, ExtrudeFeature)
    )
    return len(Operations) == 2 or any(
        Entry.operation == BooleanOp.KCutOperation
        and isinstance(Entry.definition, ExtrudeFeature)
        and Entry.definition.end_condition == ExtrudeEnd.KBlind
        for Entry in Operations
    )


# projection attributes belong to the editing record and cannot change the neutral geometry
def CurrentPocket(Document: CadDocument) -> PocketPlan:
    Locator = Document.metadata.get(KPartLocator)
    if type(Locator) is not str:
        raise ValueError("Missing original pocket destination")
    return ProjectPocket(PartDesign(Document, Locator))
