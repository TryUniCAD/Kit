from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.CheckPlainScope import CheckPlainScope
from convert.adapters.solidworks.Core.Preparation.Joined.PlanJoined import PlanJoined
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.AxisIntent import (
    AxisIntent,
)
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.AxisSupports import (
    AxisSupports,
)
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.CheckAxisStep import (
    CheckAxisStep,
)
from interchange.document.Models.DocumentModel import CadDocument


# check the complete typed model before isolating the two producers for their shared joined stock checks
def PlanAxis(Document: CadDocument) -> AxisIntent:
    CheckPlainScope(Document)
    Document.assert_valid()
    if len(Document.feature_timeline) != 3:
        raise ValueError("axis stock requires two bosses and one reference feature")
    Front = AxisSupports(Document)
    Joined = ReplaceValue(
        Document,
        feature_timeline=Document.feature_timeline[:2],
        support_planes=(Front,),
        selections=(),
    )
    Plate, Raised = PlanJoined(Joined)
    if Plate.VerticesValue[0] != (0.0, 0.0):
        raise ValueError("finite axis measurements require an origin based plate")
    return AxisIntent(Plate, Raised, CheckAxisStep(Document, Raised.DepthValue))
