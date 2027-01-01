from collections.abc import Mapping
from math import isfinite as IsFinite
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import (
    ChmfEdgePlan,
)
from convert.adapters.solidworks.Core.Adapter import FeatureId, ParamId
from convert.adapters.solidworks.Core.Native import KRefSupportSource
from convert.adapters.solidworks.Core.Preparation.Chamfers.PlanChmfPart import (
    PlanChmfPart,
)
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import (
    KPartEpoch,
    KPartLocator,
    KPartSizes,
)
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumDocument import Capability

# driver ids retain the original mode but do not say which incident face was selected before the edit
KFaceSwap = "solidworks.chamfer_face_swapped"


# the writer allocates each driving dimension before allocating its feature from the same stock frontier
def ChamferOwner(Document: CadDocument, Count: int) -> int:
    Bevel = Document.feature_timeline[1]
    return int(Bevel.id.rsplit(":", 1)[-1]) - len(Bevel.parameter_ids) + Count


# both selections belong to the newly allocated chamfer while their paths still point at the stock
def ChamferPicks(NativeId: int) -> tuple[str, str]:
    return (
        f"sldprt:selection:{NativeId}:edge",
        f"sldprt:selection:{NativeId}:distance-face",
    )


# the second driver must belong to the same bevel as the first even when the stock also calls its depth d1
def CheckBevelIds(Document: CadDocument, Original: set[str]) -> None:
    Boss, Bevel = Document.feature_timeline
    NativeId = ChamferOwner(Document, len(Bevel.parameter_ids))
    First = ParamId(NativeId, "D1")
    Other = ParamId(NativeId, "D3")
    if (
        FeatureId(NativeId) != Bevel.id
        or Bevel.parameter_ids not in ((First,), (First, Other))
        or tuple(Driver.id for Driver in Document.parameters)
        != (*Boss.parameter_ids, *Bevel.parameter_ids)
        or any(Driver.provenance is not None for Driver in Document.parameters)
        or Bevel.selection_ids != ChamferPicks(NativeId)
        or tuple(Pick.id for Pick in Document.selections) != Bevel.selection_ids
    ):
        raise ValueError(
            "Measured chamfer requires ordered native driver and selection owners"
        )
    Stock = Boss.parameter_ids[0]
    Single = ChamferOwner(Document, 1)
    Pair = ChamferOwner(Document, 2)
    if Original not in (
        {Stock, ParamId(Single, "D1")},
        {Stock, ParamId(Pair, "D1"), ParamId(Pair, "D3")},
    ):
        raise ValueError("Chamfer dimensions disagree with the original driver owners")


# only a validated generated projection can change driver count without losing an unrelated feature or selection
def ChamferEdit(Document: CadDocument) -> ChmfEdgePlan:
    Document.assert_valid()
    Locator = Document.metadata.get(KPartLocator)
    Recorded = Document.metadata.get(KPartSizes)
    Keys = {"name", KPartLocator, KPartEpoch, KPartSizes}
    if (
        type(Locator) is not str
        or type(Document.metadata.get(KPartEpoch)) is not int
        or not isinstance(Recorded, Mapping)
        or set(Document.metadata) not in (Keys, Keys | {KFaceSwap})
        or Document.metadata.get(KFaceSwap, True) is not True
        or Document.capabilities != KPartWriteCaps | {Capability.KSelections}
        or len(Document.sketches) != 1
        or Document.sketches[0].attributes
        != {"support_plane_source": KRefSupportSource}
    ):
        raise ValueError("Chamfer edits require a generated edge chamfer projection")
    Plan = PlanChmfPart(PartDesign(Document, Locator))
    _ = ReadPartSizes(Document)
    Sizes = CastValue(Mapping[str, object], Recorded)
    if Plan.StockValue.NameValue != Document.metadata["name"] or any(
        type(Value) is not float or not IsFinite(Value) or Value <= 0
        for Value in Sizes.values()
    ):
        raise ValueError("Measured chamfer requires its source name and positive sizes")
    CheckBevelIds(Document, set(Sizes))
    return Plan.EdgeValue
