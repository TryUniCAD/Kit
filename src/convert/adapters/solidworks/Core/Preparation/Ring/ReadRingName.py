from convert.adapters.solidworks.Core.Preparation.StockCut.ReadStockName import (
    ReadStockName,
)
from interchange.document.Models.DocumentModel import CadDocument


# collisions with other owners or default features would make native parameter paths ambiguous
def ReadRingName(DocumentValue: CadDocument) -> str:
    NameValue = ReadStockName(DocumentValue)
    Profile = DocumentValue.sketches[0]
    Feature = DocumentValue.feature_timeline[0]
    Labels = (Profile.name, Feature.name)
    if not NameValue.isprintable() or any(
        not Label.isprintable()
        or Label.strip() != Label
        or Label.casefold() == "right plane"
        or "@" in Label
        for Label in Labels
    ):
        raise ValueError("ring names must identify printable native owners")
    IdValues = (
        DocumentValue.configurations[0].id,
        DocumentValue.support_planes[0].id,
        Profile.id,
        Feature.id,
        DocumentValue.bodies[0].id,
        *(Driver.id for Driver in DocumentValue.parameters),
        *(Entity.id for Entity in Profile.entities),
        *(Relation.id for Relation in Profile.constraints),
    )
    if any(not Identifier.strip() for Identifier in IdValues) or len(
        set(IdValues)
    ) != len(IdValues):
        raise ValueError("the ring requires distinct nonempty owner identities")
    return NameValue
