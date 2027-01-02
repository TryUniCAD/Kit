from dataclasses import replace as Replace
from io import BytesIO
from pathlib import Path as FilePath
from tempfile import TemporaryDirectory

from pytest import mark as MarkTests, raises as ExpectError

from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PrepareOffPart import (
    PrepareOffPart,
)
from interchange.Enums.EnumValues import ParameterRole
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.SharedOffset.ReadOffsetCase import ReadOffsetCase


# three dimensions share the same name so a plausible label cannot establish which distance drives the datum
@MarkTests.parametrize("Change", ("owner", "role", "key", "distance", "unit", "zero"))
def TestDatumDrive(Change: str) -> None:
    Document, WrittenAt, Options = ReadOffsetCase("Top")
    Driver, Radius, Depth = Document.parameters
    Altered = {
        "owner": Replace(Driver, owner_id=Depth.owner_id),
        "role": Replace(Driver, role=ParameterRole.KDriven),
        "key": Replace(Driver, name="D2"),
        "distance": Replace(Driver, value=Radius.value),
        "unit": Replace(Driver, value=Replace(Driver.value, unit="m")),
        "zero": Replace(Driver, value=Replace(Driver.value, value=0.0)),
    }[Change]
    Broken = Replace(Document, parameters=(Altered, Radius, Depth))
    Broken.assert_valid()
    Target = BytesIO(b"existing")
    with ExpectError(ValueError):
        _ = PrepareOffPart(Broken, Target, WrittenAt, Options)
    assert Target.getvalue() == b"existing"


# valid neutral links can still misidentify which support carries the sketch or which feature depends on the plane
@MarkTests.parametrize(
    "Change", ("driver", "support", "parent", "suppressed", "extra", "status")
)
def TestPlaneLinks(Change: str) -> None:
    Document, WrittenAt, Options = ReadOffsetCase("Front")
    Datum, Extrusion = Document.feature_timeline
    Parent, Carrier = Document.support_planes
    (Sketch,) = Document.sketches
    if Change == "driver":
        Wrong = Replace(Carrier, offset_parameter_id=Sketch.parameter_ids[0])
        Broken = Replace(Document, support_planes=(Parent, Wrong))
    elif Change == "support":
        Broken = Replace(
            Document, sketches=(Replace(Sketch, support_plane_id=Parent.id),)
        )
    elif Change == "parent":
        Broken = Replace(
            Document, feature_timeline=(Datum, Replace(Extrusion, input_feature_ids=()))
        )
    elif Change == "suppressed":
        Broken = Replace(
            Document, feature_timeline=(Replace(Datum, suppressed=True), Extrusion)
        )
    elif Change == "extra":
        Extra = Replace(Carrier, attributes={"angle": 0.25})
        Broken = Replace(Document, support_planes=(Parent, Extra))
    else:
        assert Change == "status"
        Broken = Replace(
            Document,
            metadata={**Document.metadata, "kit.research_read_status": "unqualified"},
        )
    Broken.assert_valid()
    Target = BytesIO(b"existing")
    with ExpectError(ValueError):
        _ = PrepareOffPart(Broken, Target, WrittenAt, Options)
    assert Target.getvalue() == b"existing"


# a correct magnitude cannot compensate for a flipped origin or rotated sketch axes
def TestPlaneFrame() -> None:
    Document, WrittenAt, Options = ReadOffsetCase("Top")
    Parent, Carrier = Document.support_planes
    Frame = Carrier.transform
    Target = BytesIO(b"existing")
    assert PrepareOffPart(Document, Target, WrittenAt, Options).BytesValue
    for Changed in (
        Replace(Frame, origin=Replace(Frame.origin, y=-Frame.origin.y)),
        Replace(Frame, x_axis=Frame.y_axis, y_axis=SpaceVector(-1.0, 0.0, 0.0)),
    ):
        Altered = Replace(Carrier, transform=Changed)
        Broken = Replace(Document, support_planes=(Parent, Altered))
        with ExpectError(ValueError, match="placement"):
            _ = PrepareOffPart(Broken, Target, WrittenAt, Options)
        assert Target.getvalue() == b"existing"


# an unrelated configuration or self locator must fail before an existing destination can be replaced
def TestOffsetPath() -> None:
    Document, WrittenAt, Options = ReadOffsetCase("Right")
    Target = BytesIO(b"existing")
    Invalid = Replace(Options, configuration="Missing")
    with ExpectError(ValueError, match="configuration"):
        _ = PrepareOffPart(Document, Target, WrittenAt, Invalid)
    with ExpectError(ValueError, match="final destination"):
        _ = PrepareOffPart(Document, Target, WrittenAt)
    assert Target.getvalue() == b"existing"
    with TemporaryDirectory() as Folder:
        Existing = FilePath(Folder) / "OtherPart.SLDPRT"
        _ = Existing.write_bytes(b"existing")
        with ExpectError(ValueError, match="filenames"):
            _ = PrepareOffPart(Document, Existing, WrittenAt, Options)
        with ExpectError(ValueError, match="basename"):
            _ = PrepareOffPart(Document, Existing, WrittenAt)
        assert Existing.read_bytes() == b"existing"
