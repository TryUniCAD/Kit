from convert.adapters.base.ReadOptions import ReadOptions
from interchange.document.Models.DocumentFilter import FilterDocument
from interchange.document.Models.DocumentModel import CadDocument
from interchange.document.Models.DocumentWalk import WalkDocuments
from interchange.Payloads.PayloadRoles import PayloadRole


# the writer needs the excluded payload inventory while callers still receive the requested geometry view
def ProjectJsonRead(
    Document: CadDocument, Settings: ReadOptions
) -> tuple[CadDocument, frozenset[str]]:
    ExcludedRoles: set[PayloadRole] = set()
    if not Settings.include_brep:
        ExcludedRoles.add(PayloadRole.KBrep)
    if not Settings.include_tessellation:
        ExcludedRoles.add(PayloadRole.KTessellation)
    PresentRoles = frozenset(
        Payload.role.value
        for PartValue in WalkDocuments(Document)
        for Payload in PartValue.brep_payloads
        if Payload.role in ExcludedRoles
    )
    return (
        FilterDocument(
            Document,
            IncludeBrep=Settings.include_brep,
            IncludeMesh=Settings.include_tessellation,
            KeepPayloads=False,
        ),
        PresentRoles,
    )
