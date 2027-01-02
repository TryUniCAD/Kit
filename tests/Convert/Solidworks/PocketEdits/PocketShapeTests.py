from dataclasses import replace as ReplaceValue

from convert.api.EditPartSizes import EditPartSizes
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.PocketEdits.ReadPocketEdit import ReadPocketEdit
from tests.Convert.Solidworks.PocketEdits.RefusePocket import RefusePocket


# a valid change to a driver must not hide a different extrusion axis or an unrelated sketch centre
def TestPocketAxis() -> None:
    Original = ReadPocketEdit("SdkPocketA", False, False)
    Edited = EditPartSizes(Original, {Original.parameters[1].id: 6.25})
    for Owner in Edited.feature_timeline:
        Definition = Owner.definition
        assert isinstance(Definition, ExtrudeFeature)
        OffAxis = ReplaceValue(Definition, direction=SpaceVector(0.6, 0.0, 0.8))
        Reversed = ReplaceValue(Definition, reversed=True)
        for Invalid in (OffAxis, Reversed):
            Changed = tuple(
                (
                    ReplaceValue(StepValue, definition=Invalid)
                    if StepValue.id == Owner.id
                    else StepValue
                )
                for StepValue in Edited.feature_timeline
            )
            RefusePocket(ReplaceValue(Edited, feature_timeline=Changed))
    Outline, Profile = Edited.sketches
    (Entity,) = Profile.entities
    Curve = Entity.geometry
    assert isinstance(Curve, CircleGeometry)
    Shifted = ReplaceValue(Curve, center=ReplaceValue(Curve.center, x=5.0))
    Moved = ReplaceValue(Profile, entities=(ReplaceValue(Entity, geometry=Shifted),))
    RefusePocket(ReplaceValue(Edited, sketches=(Outline, Moved)))


# stale drivers and changed owners must fail even when each referenced identifier still resolves in the document
def TestPocketLinks() -> None:
    Original = ReadPocketEdit("SdkPocketWideBeta", True, False)
    First = EditPartSizes(Original, {Original.parameters[1].id: 9.25})
    Edited = EditPartSizes(
        First, {First.parameters[-1].id: 5.5, First.parameters[1].id: 7.5}
    )
    Stock, Cutter = Edited.feature_timeline
    Length, Radial, Depth = Edited.parameters
    Other = ReplaceValue(Depth, owner_id=Stock.id)
    Wrong = ReplaceValue(Radial, owner_id=Cutter.id)
    Partial = ReplaceValue(Cutter, input_feature_ids=())
    for Changed in (
        ReplaceValue(Edited, parameters=(Length, Radial, Other)),
        ReplaceValue(Edited, parameters=(Length, Wrong, Depth)),
        ReplaceValue(Edited, feature_timeline=(Stock, Partial)),
        ReplaceValue(Edited, feature_timeline=First.feature_timeline),
        ReplaceValue(Edited, sketches=First.sketches),
    ):
        RefusePocket(Changed)
