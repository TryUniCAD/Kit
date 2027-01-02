from convert.api.PreviewHole import SimpleHoleSpec
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryCurves import (
    CircleGeometry,
    LineGeometry,
    PointGeometry,
)
from interchange.geometry.Models.Sketch import ConstraintRef
from interchange.geometry.Models.VectorPlane import PlaneVector


# the driven circle must remain attached to its own fixed origin independently of both stock spans
def CheckHoleSketch(Document: CadDocument, Sizes: SimpleHoleSpec) -> None:
    Outline, Profile = Document.sketches
    Drivers = {Driver.name: Driver for Driver in Document.parameters}
    Corners = (
        PlaneVector(0.0, 0.0),
        PlaneVector(Sizes.Width, 0.0),
        PlaneVector(Sizes.Width, Sizes.Height),
        PlaneVector(0.0, Sizes.Height),
    )
    assert Outline.closed_profile_entity_ids == (
        tuple(EdgeValue.id for EdgeValue in Outline.entities),
    )
    for Index, (EdgeValue, Start) in enumerate(
        zip(Outline.entities, Corners, strict=True)
    ):
        assert not EdgeValue.construction
        assert EdgeValue.geometry == LineGeometry(Start, Corners[(Index + 1) % 4])
    (Circle,) = (Member for Member in Profile.entities if not Member.construction)
    (Origin,) = (Member for Member in Profile.entities if Member.construction)
    assert Origin.fixed and Origin.geometry == PointGeometry(PlaneVector(0.0, 0.0))
    assert Profile.closed_profile_entity_ids == ((Circle.id,),)
    assert Circle.geometry == CircleGeometry(
        PlaneVector(Sizes.CenterX, Sizes.CenterY), Sizes.Diameter / 2.0
    )
    for Sketch, Labels in (
        (Outline, ("Width", "Height")),
        (Profile, ("CenterX", "CenterY", "Diameter")),
    ):
        assert set(Sketch.parameter_ids) == {Drivers[Label].id for Label in Labels}
        for Label in Labels:
            Driver = Drivers[Label]
            assert Driver.owner_id == Sketch.id
            (Bound,) = (
                RuleValue
                for RuleValue in Sketch.constraints
                if RuleValue.parameter_id == Driver.id
            )
            assert Bound.driving and not Bound.suppressed
            if Label == "Diameter":
                assert Bound.kind == "diameter" and Bound.references == (
                    ConstraintRef(Circle.id),
                )
            else:
                AlongWidth = Label in ("Width", "CenterX")
                assert Bound.kind == ("distance_x" if AlongWidth else "distance_y")
                if Sketch == Profile:
                    assert Bound.references == (
                        ConstraintRef(Origin.id),
                        ConstraintRef(Circle.id, "center"),
                    )
                else:
                    Segment = Outline.entities[0 if AlongWidth else 1]
                    assert Bound.references == (
                        ConstraintRef(Segment.id, "start"),
                        ConstraintRef(Segment.id, "end"),
                    )
