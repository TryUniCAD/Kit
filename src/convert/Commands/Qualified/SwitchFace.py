from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import (
    ChmfEdgePlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadRectSketch import (
    ReadRectSketch,
)
from convert.Commands.Qualified.ChamferEdit import KFaceSwap
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorSpace import SpaceVector


# the signed station on the common edge chooses the correct side of the block on either incident plane
def FaceCenter(
    EdgeValue: SpaceVector, Middle: SpaceVector, AxisIndex: int
) -> SpaceVector:
    return SpaceVector(
        EdgeValue.x if AxisIndex == 0 else Middle.x,
        EdgeValue.y if AxisIndex == 1 else Middle.y,
        EdgeValue.z if AxisIndex == 2 else Middle.z,
    )


# changing the distance face must keep the original edge and preserve enough information to undo the pick
def SwitchFace(Document: CadDocument, EdgePlan: ChmfEdgePlan) -> CadDocument:
    EdgeValue, FaceValue = Document.selections
    Point = EdgeValue.point
    if Point is None:
        raise ValueError("A chamfer requires a selected edge")
    Profile = ReplaceValue(Document.sketches[0], attributes=FreezeMapping())
    Corners = ReadRectSketch(Profile, 1.0)
    XValues, YValues = zip(*Corners, strict=True)
    Middle = SpaceVector(
        (min(XValues) + max(XValues)) / 2,
        (min(YValues) + max(YValues)) / 2,
        float(Document.parameters[0].value.value) / 2,
    )
    if FaceValue.point != FaceCenter(Point, Middle, EdgePlan.DistanceAxis):
        raise ValueError("Changing the chamfer face requires the generated face centre")
    Other = next(
        Index
        for Index in range(3)
        if Index not in (EdgePlan.DistanceAxis, EdgePlan.EdgeAxis)
    )
    Updated = ReplaceValue(FaceValue, point=FaceCenter(Point, Middle, Other))
    Metadata = dict(Document.metadata)
    if KFaceSwap in Metadata:
        del Metadata[KFaceSwap]
    else:
        Metadata[KFaceSwap] = True
    return ReplaceValue(
        Document, selections=(EdgeValue, Updated), metadata=FreezeMapping(Metadata)
    )
