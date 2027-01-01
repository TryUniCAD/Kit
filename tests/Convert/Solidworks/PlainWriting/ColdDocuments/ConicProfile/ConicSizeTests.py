from dataclasses import replace as ReplaceValue
from io import BytesIO

from pytest import mark as MarkTests, raises as ExpectError

from convert import write_document as WriteDocument
from convert.api.EditBossProfile import EditBossProfile
from convert.api.EditPartSizes import EditPartSizes
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ConicProfile.MakeConicCase import (
    MakeConicCase,
)


# omitting the convention must preserve the original radial relation when a subsequent size edit drives the circle
@MarkTests.parametrize("Diameter", (False, True))
def TestConicSizes(Diameter: bool) -> None:
    Model, _ = MakeConicCase(False, Diameter)
    Other, _ = MakeConicCase(False, not Diameter)
    (Profile,) = Model.sketches
    Original = Profile.entities[0].geometry
    Target = Other.sketches[0].entities[0].geometry
    assert type(Original) is CircleGeometry and type(Target) is CircleGeometry
    Moved = EditBossProfile(Model, ReplaceValue(Original, center=Target.center))
    assert Moved.parameters == Model.parameters
    assert Moved.sketches[0].constraints == Profile.constraints
    (RadialId,) = Profile.parameter_ids
    Length = Target.radius * (2 if Diameter else 1)
    Resized = EditPartSizes(Moved, {RadialId: Length})
    assert Resized.sketches[0].entities[0].geometry == Target
    assert EditBossProfile(Resized, Original).to_json() == Model.to_json()


# a profile edit with unchanged driving lengths must still regenerate and require its own exact measurement
@MarkTests.parametrize("Ellipse", (False, True))
def TestConicReject(Ellipse: bool) -> None:
    Model, Values = MakeConicCase(Ellipse, False)
    Other, _ = MakeConicCase(Ellipse, True)
    Source = Model.sketches[0].entities[0].geometry
    Target = Other.sketches[0].entities[0].geometry
    if type(Source) is CircleGeometry:
        assert type(Target) is CircleGeometry
        Target = ReplaceValue(Source, center=Target.center)
    else:
        assert type(Target) is EllipseGeometry
    Edited = EditBossProfile(Model, Target)
    assert Edited.parameters == Model.parameters
    assert Edited.sketches[0].entities[0].geometry == Target
    Output = BytesIO(b"untouched")
    with ExpectError(ValueError, match="no unique exact native measurement"):
        _ = WriteDocument(
            Edited, Output, destination_format="solidworks.sldprt", values=Values
        )
    assert Output.getvalue() == b"untouched" and Output.tell() == 0
