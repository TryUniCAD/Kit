from dataclasses import replace as ReplaceValue

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import SldprtFormatError
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Pockets.PocketBody import (
    PocketBody,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.PocketDesign import (
    PocketDesign,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.PocketOwner import (
    PocketOwner,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# only the removed material contributes a negative moment to the measured stock
def PocketSolid(Design: CadDocument, Owner: PocketOwner) -> CadDocument:
    (BodyValue,) = Design.bodies
    PlanValue = Owner.PlanValue
    Stock = PlanValue.BossValue
    Circle = PlanValue.CircleValue
    CenterX, CenterY = Circle.CenterValue
    Model, Summary, Centre = PocketBody(
        BodyValue.id,
        Owner.FrameValue,
        tuple(
            (Across / 0.001, Upward / 0.001) for Across, Upward in Stock.VerticesValue
        ),
        Stock.DepthValue / 0.001,
        (CenterX / 0.001, CenterY / 0.001),
        Circle.RadiusValue / 0.001,
        PlanValue.EndValue.DepthValue / 0.001,
    )
    if Model.validate(frozenset((BodyValue.id,))):
        raise ValueError("invalid generated blind pocket topology")
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    Result = ReplaceValue(BodyValue, topology=Summary, attributes=Attributes)
    return ReplaceValue(Design, bodies=(Result,), brep=Model)


# both projections share one editable design and the same ordered stream verification
def ShowPocket(
    Document: CadDocument,
    Owner: PocketOwner,
    Settings: ReadOptions,
) -> CadDocument:
    try:
        Design = PocketDesign(Document, Owner)
        Design.assert_valid()
        return PocketSolid(Design, Owner) if Settings.include_brep else Design
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Settings.strict:
            raise SldprtFormatError(
                "Generated pocket has no proven design or solid"
            ) from ErrorInfo
        return Document
