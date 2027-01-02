from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CheckPlainLinks import (
    CheckPlainLinks,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.RequireBossDef import (
    RequireBossDef,
)
from interchange.document.Models.DocumentModel import CadDocument


# the signed extrusion must create the sole body from the whole sketch with one literal driving length
def ReadRingDepth(DocumentValue: CadDocument) -> float:
    Feature = DocumentValue.feature_timeline[0]
    Definition = RequireBossDef(Feature)
    (Driver,) = (
        Param for Param in DocumentValue.parameters if Param.owner_id == Feature.id
    )
    CheckPlainLinks(DocumentValue, Definition, DriverValue=Driver)
    if (
        type(Feature.order) is not int
        or Feature.order != 0
        or Feature.OutputBodyIds
        or Feature.suppressed is not False
        or Definition.reversed is not False
        or Definition.symmetric is not False
        or Definition.length is None
        or type(Definition.length.value) not in (int, float)
        or type(Driver.value.value) not in (int, float)
        or Driver.value.unit != "mm"
    ):
        raise ValueError(
            "the ring requires one unextended forward blind boss with a millimetre depth"
        )
    Frame = DocumentValue.support_planes[0].transform
    Basis = (
        Frame.origin,
        Frame.x_axis,
        Frame.y_axis,
        Frame.z_axis,
        Definition.direction or Frame.z_axis,
    )
    if any(
        type(Coord) not in (int, float)
        for AxisValue in Basis
        for Coord in (AxisValue.x, AxisValue.y, AxisValue.z)
    ):
        raise ValueError("the ring support and direction require numeric coordinates")
    return ReadLength(Driver.value)
