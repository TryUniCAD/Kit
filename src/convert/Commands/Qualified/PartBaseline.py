from collections.abc import Mapping

from convert.Commands.Qualified.ChamferEdit import KFaceSwap
from convert.Commands.Qualified.ChangeChamfer import ChamferBaseline
from convert.Commands.Qualified.ChangeDepth import ChangeDepth
from convert.Commands.Qualified.Conics.ProfileBaseline import ProfileBaseline
from convert.Commands.Qualified.Conics.ReadProfile import KOriginalProfile
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import ChamferFeature


# the source driver set determines which edited feature needs its original ownership restored before regeneration
def PartBaseline(Document: CadDocument, Recorded: Mapping[str, float]) -> CadDocument:
    Current = set(ReadPartSizes(Document))
    Original = set(Recorded)
    if KOriginalProfile in Document.metadata:
        return ProfileBaseline(Document, Recorded)
    if KFaceSwap in Document.metadata or (
        Current != Original
        and len(Document.feature_timeline) == 2
        and type(Document.feature_timeline[1].definition) is ChamferFeature
    ):
        return ChamferBaseline(Document, Recorded)
    if Current != Original:
        if (
            len(Document.feature_timeline) != 1
            or len(Document.feature_timeline[0].parameter_ids) != 1
        ):
            raise ValueError(
                "Measured part JSON driving dimensions do not match its part"
            )
        (DepthId,) = Document.feature_timeline[0].parameter_ids
        if Current ^ Original != {DepthId}:
            raise ValueError(
                "Measured part JSON driving dimensions do not match its part"
            )
        Document = ChangeDepth(Document, DepthId not in Original)
    return SetPartSizes(Document, Recorded)
