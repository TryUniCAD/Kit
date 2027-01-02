from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.Projection.BindOffParams import (
    BindOffDriver,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.PocketOwner import (
    PocketOwner,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, Sketch, SketchRelation
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Parameter


# a free circle has no hidden size relation and only a driven circle has a fixed centre
def ToolProfile(
    Profile: Sketch, Owner: PocketOwner, Drivers: tuple[Parameter, ...]
) -> Sketch:
    (Entity,) = Profile.entities
    Circle = Owner.PlanValue.CircleValue
    Center = PlaneVector(*(Value / 0.001 for Value in Circle.CenterValue))
    if type(Entity.geometry) is not CircleGeometry or Entity.construction:
        raise ValueError("pocket profile requires one circular edge")
    Curve = CircleGeometry(Center, Circle.RadiusValue / 0.001)
    ModeValue = Owner.PlanValue.RadialMode
    Rules: tuple[SketchRelation, ...] = ()
    if ModeValue is not None:
        (Fixed,) = (
            Relation for Relation in Profile.constraints if Relation.kind == "fixed"
        )
        Driver = Drivers[1]
        if Profile.parameter_ids != (Driver.id,) or Fixed.references != (
            ConstraintRef(Entity.id, "center"),
        ):
            raise ValueError("pocket circle lost its radial owner or fixed centre")
        Rules = (
            Fixed,
            SketchRelation(
                f"{Profile.id}:size",
                ModeValue,
                (ConstraintRef(Entity.id),),
                Driver.id,
                provenance=Driver.provenance,
            ),
        )
    elif Profile.parameter_ids:
        raise ValueError("free pocket circle has an unowned parameter")
    return ReplaceValue(
        Profile,
        entities=(ReplaceValue(Entity, geometry=Curve),),
        constraints=Rules,
        closed_profile_entity_ids=((Entity.id,),),
    )


# identical public driver names refer to different feature identities and typed dimension handles
def PocketDrivers(
    Values: tuple[Parameter, ...], Owner: PocketOwner
) -> tuple[Parameter, ...]:
    Sources = (
        (
            NativeNodeId(Owner.BossValue.NodeValue),
            Owner.BossValue.DepthValue.DepthValue,
        ),
        (NativeNodeId(Owner.CutValue.ProfileValue), Owner.RadialValue),
        (NativeNodeId(Owner.CutValue.NodeValue), Owner.CutValue.DepthValue.DepthValue),
    )
    ByOwner = {Driver.owner_id: Driver for Driver in Values}
    if len(ByOwner) != len(Values) or len(Values) != 2 + int(
        Owner.RadialValue is not None
    ):
        raise ValueError("pocket driver ownership is ambiguous")
    return tuple(
        BindOffDriver(ByOwner[f"sldprt:feature:{NativeId}"], NativeId, Source)
        for NativeId, Source in Sources
        if Source is not None
    )


# an inward default on the native cut means its reverse bit produces forward neutral travel from the base face
def PocketDesign(Document: CadDocument, Owner: PocketOwner) -> CadDocument:
    Drivers = PocketDrivers(Document.parameters, Owner)
    Outline, Profile = Document.sketches
    (BodyValue,) = Document.bodies
    (Plane,) = (
        Entry
        for Entry in Document.support_planes
        if Entry.id == Outline.support_plane_id
    )
    (Stock,) = (
        Entry for Entry in Document.feature_timeline if Entry.id == Drivers[0].owner_id
    )
    (Cutter,) = (
        Entry for Entry in Document.feature_timeline if Entry.id == Drivers[-1].owner_id
    )
    if (
        Plane.transform != Owner.FrameValue
        or Profile.support_plane_id != Plane.id
        or BodyValue.final_feature_id != Cutter.id
        or Stock.id not in Cutter.input_feature_ids
        or Stock.operation != BooleanOp.KCreate
        or Cutter.operation != BooleanOp.KCutOperation
        or Stock.sketch_id != Outline.id
        or Cutter.sketch_id != Profile.id
        or Stock.parameter_ids != (Drivers[0].id,)
        or Cutter.parameter_ids != (Drivers[-1].id,)
        or type(Stock.definition) is not ExtrudeFeature
        or Stock.definition.reversed
        or type(Cutter.definition) is not ExtrudeFeature
        or Stock.definition.length != Drivers[0].value
        or Cutter.definition.length != Drivers[-1].value
        or Cutter.attributes.get("direction_code") != 1
        or Stock.suppressed
        or Cutter.suppressed
    ):
        raise ValueError("pocket lost its active stock or sketch support")
    ToolValue = ToolProfile(Profile, Owner, Drivers)
    CutValue = ReplaceValue(
        Cutter, definition=ReplaceValue(Cutter.definition, reversed=False)
    )
    return ReplaceValue(
        Document,
        parameters=Drivers,
        sketches=(Outline, ToolValue),
        bodies=(ReplaceValue(BodyValue, name=Stock.name),),
        feature_timeline=tuple(
            CutValue if Entry is Cutter else Entry
            for Entry in Document.feature_timeline
        ),
    )
