from dataclasses import replace as Replace
from io import BytesIO

from pytest import raises as ExpectError

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.Capsules.PrepareCapsule import (
    PrepareCapsule,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumValues import ParameterRole
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import MakeCapsuleDoc


# a malformed neutral design must fail before an existing destination can be replaced
def RefuseCapsule(Document: CadDocument) -> None:
    Target = BytesIO(b"existing")
    Locator = "C:\\Kit\\Capsules\\" + str(Document.metadata["name"]) + ".SLDPRT"
    Options = WriteOptions(values={"final_destination": Locator})
    with ExpectError(ValueError):
        _ = PrepareCapsule(Document, Target, 1794700000, Options)
    assert Target.getvalue() == b"existing"


# matching curve counts alone cannot justify repairing an open join or silently reversing an arc
def TestArcJoins() -> None:
    Document = MakeCapsuleDoc("Front")
    (Profile,) = Document.sketches
    Lower, Right, Upper, LeftArc = Profile.entities
    Curve = Right.geometry
    assert isinstance(Curve, ArcGeometry)
    for Changed in (
        Replace(Curve, radius=Curve.radius * 1.1),
        Replace(Curve, center=Replace(Curve.center, x=Curve.center.x + 0.001)),
        Replace(Curve, end_angle=Curve.end_angle - 0.02),
        Replace(Curve, start_angle=Curve.end_angle, end_angle=Curve.start_angle),
    ):
        Edges = (Lower, Replace(Right, geometry=Changed), Upper, LeftArc)
        RefuseCapsule(Replace(Document, sketches=(Replace(Profile, entities=Edges),)))
    Segment = Lower.geometry
    assert isinstance(Segment, LineGeometry)
    Displaced = Replace(Segment.end, y=Segment.end.y + 0.001)
    Broken = Replace(Lower, geometry=Replace(Segment, end=Displaced))
    ChangedLoop = Replace(Profile, entities=(Broken, Right, Upper, LeftArc))
    RefuseCapsule(Replace(Document, sketches=(ChangedLoop,)))


# unsupported placement and profile semantics must not be discarded to obtain a plausible contour
def TestCapsuleLoop() -> None:
    Document = MakeCapsuleDoc("Top")
    (Profile,) = Document.sketches
    (Boundary,) = Profile.closed_profile_entity_ids
    for Broken in (
        Replace(Profile, closed_profile_entity_ids=()),
        Replace(Profile, closed_profile_entity_ids=(tuple(reversed(Boundary)),)),
        Replace(Profile, suppressed=True),
        Replace(
            Profile,
            entities=(
                Replace(Profile.entities[0], construction=True),
                *Profile.entities[1:],
            ),
        ),
    ):
        RefuseCapsule(Replace(Document, sketches=(Broken,)))
    (Plane,) = Document.support_planes
    Moved = Replace(Plane.transform.origin, y=0.004)
    Shifted = Replace(Plane, transform=Replace(Plane.transform, origin=Moved))
    RefuseCapsule(Replace(Document, support_planes=(Shifted,)))


# identical labels and plausible distances do not establish ownership of a forward blind driver
def TestBlindDrive() -> None:
    Document = MakeCapsuleDoc("Front")
    (Driver,) = Document.parameters
    for Broken in (
        Replace(Driver, owner_id=Document.sketches[0].id),
        Replace(Driver, role=ParameterRole.KDriven),
        Replace(Driver, value=Replace(Driver.value, value=0.021)),
    ):
        RefuseCapsule(Replace(Document, parameters=(Broken,)))
    (Feature,) = Document.feature_timeline
    assert isinstance(Feature.definition, ExtrudeFeature)
    Reverse = Replace(Feature, definition=Replace(Feature.definition, reversed=True))
    RefuseCapsule(Replace(Document, feature_timeline=(Reverse,)))
    RefuseCapsule(MakeCapsuleDoc("Top", DepthMetres=0.0))


# a valid profile cannot authorize another configuration or a different native part identity
def TestCapsulePath() -> None:
    Document = MakeCapsuleDoc("Top")
    Target = BytesIO(b"existing")
    Options = WriteOptions(
        values={"final_destination": r"C:\Kit\Capsules\CapsuleBossTwo.SLDPRT"}
    )
    with ExpectError(ValueError, match="configuration"):
        _ = PrepareCapsule(
            Document, Target, 1794700000, Replace(Options, configuration="Missing")
        )
    Wrong = WriteOptions(values={"final_destination": r"C:\Kit\Capsules\Other.SLDPRT"})
    with ExpectError(ValueError, match="basename"):
        _ = PrepareCapsule(Document, Target, 1794700000, Wrong)
    assert Target.getvalue() == b"existing"
