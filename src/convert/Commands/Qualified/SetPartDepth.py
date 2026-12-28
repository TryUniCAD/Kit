from dataclasses import replace as ReplaceValue
from math import isfinite as IsFinite

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.RequireBossDef import (
    RequireBossDef,
)
from interchange.document.Models.DocumentModel import CadDocument


# proving a depth edit requires one shared length across the driving parameter and its owning extrusion
def SetPartDepth(Document: CadDocument, Depth: float) -> CadDocument:
    if len(Document.parameters) != 1 or len(Document.feature_timeline) != 1:
        raise ValueError("Measured part JSON requires one extrusion and one D1")
    Driver = Document.parameters[0]
    Feature = Document.feature_timeline[0]
    Definition = RequireBossDef(Feature)
    Length = Driver.value
    if (
        Length.unit != "mm"
        or Definition.length is None
        or Definition.length != Length
        or type(Definition.length.value) is not float
        or type(Length.value) is not float
        or not IsFinite(Length.value)
        or Length.value <= 0
    ):
        raise ValueError(
            "Measured part JSON requires matching positive millimetre lengths"
        )
    Changed = ReplaceValue(Length, value=Depth)
    Extent = ReplaceValue(Definition.length, value=Depth)
    return ReplaceValue(
        Document,
        parameters=(ReplaceValue(Driver, value=Changed),),
        feature_timeline=(
            ReplaceValue(Feature, definition=ReplaceValue(Definition, length=Extent)),
        ),
    )
