from dataclasses import replace as ReplaceValue

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Container.Container import SldprtFormatError
from convert.adapters.solidworks.Core.TypedResolved.Capsules.CapProfile import (
    CapPoints,
    CapProfile,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.CapsuleOwner import (
    CapsuleOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Capsules.CapsuleBody import (
    CapsuleBody,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.Projection.BindOffParams import (
    BindOffDriver,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature


# the typed extrusion and its public parameter must address the same sketch body and support
def CapDesign(Document: CadDocument, Owner: CapsuleOwner) -> CadDocument:
    (Profile,) = Document.sketches
    (BodyValue,) = Document.bodies
    (Driver,) = Document.parameters
    BossId = NativeNodeId(Owner.BossValue.NodeValue)
    Source = Owner.BossValue.DepthValue.DepthValue
    Length = BindOffDriver(Driver, BossId, Source)
    (Feature,) = (
        Entry for Entry in Document.feature_timeline if Entry.id == Length.owner_id
    )
    (Plane,) = (
        Carrier
        for Carrier in Document.support_planes
        if Carrier.id == Profile.support_plane_id
    )
    if (
        Plane.transform != Owner.FrameValue
        or BodyValue.final_feature_id != Feature.id
        or Feature.sketch_id != Profile.id
        or Feature.parameter_ids != (Driver.id,)
        or Feature.suppressed
        or type(Feature.definition) is not ExtrudeFeature
        or Feature.definition.length != Length.value
        or Feature.definition.reversed
    ):
        raise ValueError("generated capsule lost its forward driver or support")
    return ReplaceValue(
        Document, parameters=(Length,), sketches=(CapProfile(Profile, Owner),)
    )


# only a requested solid receives the analytic body and its independent mass properties
def CapSolid(Design: CadDocument, Owner: CapsuleOwner) -> CadDocument:
    (BodyValue,) = Design.bodies
    Depth = Owner.BossValue.DepthValue.DepthValue.value_mm
    if Depth is None:
        raise ValueError("missing capsule depth")
    Model, Summary, Centre = CapsuleBody(
        BodyValue.id,
        Owner.FrameValue,
        CapPoints(Owner),
        Depth,
        Owner.RadiusValue / 0.001,
        Owner.StartValue,
    )
    if Model.validate(frozenset((BodyValue.id,))):
        raise ValueError("invalid generated capsule topology")
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    Result = ReplaceValue(BodyValue, topology=Summary, attributes=Attributes)
    return ReplaceValue(Design, bodies=(Result,), brep=Model)


# both read modes require a closed sketch before the analytic branch can replace the original projection
def ShowCapsule(
    Document: CadDocument, Owner: CapsuleOwner, Settings: ReadOptions
) -> CadDocument:
    try:
        Bound = CapDesign(Document, Owner)
        Bound.assert_valid()
        return CapSolid(Bound, Owner) if Settings.include_brep else Bound
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Settings.strict:
            raise SldprtFormatError(
                "Generated capsule projection failed"
            ) from ErrorInfo
        return Document
