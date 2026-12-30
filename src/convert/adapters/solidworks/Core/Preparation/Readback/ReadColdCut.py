from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.adapters.solidworks.Core.Preparation.Readback.ColdPartDoc import (
    ColdPartDoc,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdBoss import (
    ReadColdBoss,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdDraw import (
    ReadColdDraw,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.Selection import Selection, SelectPathElem


# the reader reports one body so the two stock owners come from the ordered feature dependencies
def ReadColdCut(Document: CadDocument, NameValue: str) -> CadDocument:
    Extrudes = tuple(
        Feature
        for Feature in Document.feature_timeline
        if type(Feature.definition) is ExtrudeFeature
    )
    if len(Extrudes) != 3 or len(Document.sketches) != 3 or len(Document.bodies) != 1:
        raise ValueError("SOLIDWORKS cold cut requires two stocks and one cut")
    (First, Other, HoleStep), (BodyValue,) = Extrudes, Document.bodies
    HoleShape = CastValue(ExtrudeFeature, HoleStep.definition)
    Sketchers = {
        Feature.sketch_id: Feature
        for Feature in Document.feature_timeline
        if Feature.sketch_id is not None and Feature not in Extrudes
    }
    Owned = {Parameter.id: Parameter for Parameter in Document.parameters}
    Merges = tuple(
        Owned.pop(DriverId)
        for DriverId in Other.parameter_ids
        if Owned[DriverId].name == "MergeResult"
    )
    Depths = tuple(
        Parameter
        for Stock in (First, Other)
        for Parameter in Owned.values()
        if Parameter.owner_id == Stock.id
    )
    if (
        len(Depths) != 2
        or len(Owned) != 2
        or len(Merges) != 1
        or Merges[0].value.value != 1
        or Other.operation != BooleanOp.KJoin
        or HoleStep.operation != BooleanOp.KCutOperation
        or BodyValue.final_feature_id != HoleStep.id
        or First.id not in HoleStep.input_feature_ids
        or Other.id in HoleStep.input_feature_ids
    ):
        raise ValueError("SOLIDWORKS cold cut requires its actual selected first stock")
    FirstStep, FirstDepth = ReadColdBoss(First, Depths[0])
    OtherStep, OtherDepth = ReadColdBoss(
        ReplaceValue(Other, parameter_ids=(Depths[1].id,)), Depths[1]
    )
    PickValue = Selection(
        f"{HoleStep.id}:body",
        f"{First.name} body",
        (SelectPathElem("feature", First.id, "body"),),
    )
    Profiles = {Profile.id: Profile for Profile in Document.sketches}
    (Plane,) = (
        Plane
        for Plane in Document.support_planes
        if Plane.id == Profiles[HoleStep.sketch_id or ""].support_plane_id
    )
    return ColdPartDoc(
        Document,
        NameValue,
        (FirstDepth, OtherDepth),
        tuple(
            ReadColdDraw(Profile, Sketchers[Profile.id])
            for Profile in Document.sketches
        ),
        (
            FirstStep,
            ReplaceValue(OtherStep, order=1, operation=BooleanOp.KCreate),
            ReplaceValue(
                HoleStep,
                order=2,
                definition=ReplaceValue(HoleShape, direction=Plane.transform.z_axis),
                input_feature_ids=(First.id,),
                selection_ids=(PickValue.id,),
                attributes=FreezeMapping(),
                provenance=None,
            ),
        ),
        (
            ReplaceValue(
                BodyValue,
                id=f"{BodyValue.id}:untouched",
                name=Other.name,
                final_feature_id=Other.id,
            ),
            ReplaceValue(BodyValue, name=HoleStep.name),
        ),
        (PickValue,),
    )
