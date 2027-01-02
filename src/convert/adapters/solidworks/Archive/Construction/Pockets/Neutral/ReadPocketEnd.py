from convert.adapters.solidworks.Archive.Construction.Blind.BlindEndInput import (
    BlindEndInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.RequireExtrusion import (
    RequireExtrude,
)
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureExtrude import ExtrudeEnd
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.PlaneExtAxis import GetExtVector
from interchange.Records.RecordParameter import Parameter


# a forward neutral cut enters the stock only when the native inward default is reversed
def ReadPocketEnd(
    Stock: FeatureStep, Pocket: FeatureStep, Driver: Parameter
) -> BlindEndInput:
    Definition = RequireExtrude(Pocket, BooleanOp.KCutOperation, (Stock.id,))
    if (
        Definition.end_condition != ExtrudeEnd.KBlind
        or Definition.reversed is not False
        or Definition.symmetric is not False
        or Definition.second_length is not None
        or Definition.second_end_condition is not None
        or Definition.length != Driver.value
    ):
        raise ValueError("pocket requires a forward blind cut with its own depth")
    Direction = Definition.direction
    if Direction is not None and GetExtVector(Direction) != (0.0, 0.0, 1.0):
        raise ValueError("pocket must enter the stock along the Front Plane normal")
    Depth = ReadLength(Definition.length)
    if ReadLength(Driver.value) != Depth:
        raise ValueError("pocket depth must match its driving length")
    return BlindEndInput(Depth, True, 19000)
