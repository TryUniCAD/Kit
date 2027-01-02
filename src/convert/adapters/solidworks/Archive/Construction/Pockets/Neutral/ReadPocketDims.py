from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadCircParams import (
    CheckCircDrive,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordParameter import Parameter


# identical dimension names need independent owners even when both features have the same profile support
def ReadPocketDims(
    DocumentValue: CadDocument,
) -> tuple[Parameter, Parameter, Parameter | None]:
    Stock, Pocket = DocumentValue.feature_timeline
    Profile = DocumentValue.sketches[1]
    Drivers = {Driver.id: Driver for Driver in DocumentValue.parameters}
    OwnerIds = Stock.parameter_ids + Pocket.parameter_ids + Profile.parameter_ids
    if (
        len(Stock.parameter_ids) != 1
        or len(Pocket.parameter_ids) != 1
        or len(Profile.parameter_ids) > 1
        or len(OwnerIds) != len(Drivers)
        or set(OwnerIds) != set(Drivers)
    ):
        raise ValueError(
            "pocket requires two depth drivers and at most one radial driver"
        )
    StockDepth = Drivers[Stock.parameter_ids[0]]
    CutDepth = Drivers[Pocket.parameter_ids[0]]
    CheckCircDrive(StockDepth, Stock.id, "D1")
    CheckCircDrive(CutDepth, Pocket.id, "D1")
    if not Profile.parameter_ids:
        return StockDepth, CutDepth, None
    Radial = Drivers[Profile.parameter_ids[0]]
    CheckCircDrive(Radial, Profile.id, "D1")
    return StockDepth, CutDepth, Radial
