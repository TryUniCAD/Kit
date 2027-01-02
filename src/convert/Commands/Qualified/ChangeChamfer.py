from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from math import isfinite as IsFinite

from convert.adapters.solidworks.Core.Adapter import FeatureId, ParamId
from convert.Commands.Qualified.ChamferEdit import (
    ChamferEdit,
    ChamferOwner,
    ChamferPicks,
    KFaceSwap,
)
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from convert.Commands.Qualified.SwitchFace import SwitchFace
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import ChamferFeature
from interchange.Records.RecordParameter import Parameter


# changing the dimension count moves the bevel id so the result body and the complete owner graph must move with it
def BindChamfer(Document: CadDocument, Second: float | None) -> CadDocument:
    StockBoss, Bevel = Document.feature_timeline
    Stock, First, *_ = Document.parameters
    NativeId = ChamferOwner(Document, 1 if Second is None else 2)
    Owner = FeatureId(NativeId)
    Primary = ReplaceValue(First, id=ParamId(NativeId, "D1"), owner_id=Owner)
    Drivers: tuple[Parameter, ...] = (Primary,)
    Definition = ChamferFeature(Primary.value)
    if Second is not None:
        if type(Second) not in (float, int) or not IsFinite(Second) or Second <= 0:
            raise ValueError("The second chamfer setback must be finite and positive")
        Value = ReplaceValue(First.value, value=float(Second))
        Other = ReplaceValue(
            Primary, id=ParamId(NativeId, "D3"), name="D3", value=Value
        )
        Drivers = (Primary, Other)
        Definition = ChamferFeature(Primary.value, "two_distances", Value)
    Picks = ChamferPicks(NativeId)
    Changed = ReplaceValue(
        Bevel,
        id=Owner,
        definition=Definition,
        parameter_ids=tuple(Driver.id for Driver in Drivers),
        selection_ids=Picks,
    )
    return ReplaceValue(
        Document,
        parameters=(Stock, *Drivers),
        feature_timeline=(StockBoss, Changed),
        selections=tuple(
            ReplaceValue(PickValue, id=FieldName)
            for PickValue, FieldName in zip(Document.selections, Picks, strict=True)
        ),
        bodies=(ReplaceValue(Document.bodies[0], final_feature_id=Owner),),
    )


# a mode change preserves the first distance and moves its witness only when the caller requests the other face
def ChangeChamfer(
    Document: CadDocument, Second: float | None, SwapFace: bool
) -> CadDocument:
    EdgePlan = ChamferEdit(Document)
    if (len(Document.parameters) == 2) == (Second is None):
        raise ValueError("Chamfer already has the requested number of distances")
    Source = SwitchFace(Document, EdgePlan) if SwapFace else Document
    Edited = BindChamfer(Source, Second)
    _ = ChamferEdit(Edited)
    return Edited


# restoration must recover the original mode and signed face before checking the source archive independently
def ChamferBaseline(
    Document: CadDocument, Recorded: Mapping[str, float]
) -> CadDocument:
    EdgePlan = ChamferEdit(Document)
    Source = (
        SwitchFace(Document, EdgePlan) if KFaceSwap in Document.metadata else Document
    )
    Other = ParamId(ChamferOwner(Source, 2), "D3")
    Original = BindChamfer(Source, Recorded.get(Other))
    return SetPartSizes(Original, Recorded)
