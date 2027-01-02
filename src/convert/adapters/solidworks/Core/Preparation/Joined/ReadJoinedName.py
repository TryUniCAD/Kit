from convert.adapters.solidworks.Core.Preparation.DefaultPartTree import DefaultPartTree
from convert.adapters.solidworks.Core.Preparation.StockCut.ReadStockName import (
    ReadStockName,
)
from interchange.document.Models.DocumentModel import CadDocument


# using the same front support twice leaves the default right plane name reserved
def ReadJoinedName(DocumentValue: CadDocument) -> str:
    NameValue = ReadStockName(DocumentValue)
    (Plane,) = DocumentValue.support_planes
    RightName = dict(DefaultPartTree(Plane.name, 0).PlaneNames)["x"]
    Labels = (
        Plane.name,
        *(Sketch.name for Sketch in DocumentValue.sketches),
        *(Feature.name for Feature in DocumentValue.feature_timeline),
    )
    if not NameValue.isprintable() or any(
        not Label.isprintable() or Label.casefold() == RightName.casefold()
        for Label in Labels
    ):
        raise ValueError(
            "joined stock names must be printable and distinct from the Right plane"
        )
    IdValues = (
        Plane.id,
        *(Sketch.id for Sketch in DocumentValue.sketches),
        *(Feature.id for Feature in DocumentValue.feature_timeline),
        *(Driver.id for Driver in DocumentValue.parameters),
        DocumentValue.bodies[0].id,
        DocumentValue.configurations[0].id,
        f"{DocumentValue.feature_timeline[0].id}:historical-stock",
    )
    if any(not Identifier.strip() for Identifier in IdValues) or len(
        set(IdValues)
    ) != len(IdValues):
        raise ValueError("joined stock owners require distinct nonempty identities")
    return NameValue
