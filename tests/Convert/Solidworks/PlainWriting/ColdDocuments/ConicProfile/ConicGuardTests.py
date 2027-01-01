from dataclasses import replace as ReplaceValue
from io import BytesIO
from typing import cast as CastValue

from pytest import mark as MarkTests, raises as ExpectError

from convert import write_document as WriteDocument
from convert.api.EditBossProfile import EditBossProfile
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ConicProfile.ChangeProfile import (
    ChangeProfile,
)
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ConicProfile.MakeConicCase import (
    MakeConicCase,
)


# replacing the whole curve must never mask invalid radii or an inconsistent original dimension
def TestConicGuards() -> None:
    RoundModel, _ = MakeConicCase(False, False)
    OvalModel, _ = MakeConicCase(True, False)
    Circle = RoundModel.sketches[0].entities[0].geometry
    Ellipse = OvalModel.sketches[0].entities[0].geometry
    assert type(Circle) is CircleGeometry and type(Ellipse) is EllipseGeometry
    with ExpectError(ValueError):
        _ = EditBossProfile(RoundModel, Ellipse)
    with ExpectError(ValueError):
        _ = EditBossProfile(OvalModel, Circle)
    with ExpectError(ValueError):
        _ = EditBossProfile(OvalModel, Ellipse, Diameter=False)
    with ExpectError(TypeError):
        _ = EditBossProfile(RoundModel, Circle, Diameter=CastValue(bool, 1))
    with ExpectError(ValueError):
        _ = EditBossProfile(RoundModel, ReplaceValue(Circle, radius=0.0))
    with ExpectError(ValueError):
        _ = EditBossProfile(OvalModel, ReplaceValue(Ellipse, minor_radius=-1.0))
    Depth, Radial = RoundModel.parameters
    Stale = ReplaceValue(Radial, value=Depth.value)
    with ExpectError(ValueError):
        _ = EditBossProfile(
            ReplaceValue(RoundModel, parameters=(Depth, Stale)), Circle, Diameter=True
        )


# a measured destination cannot validate a forged source or a missing original profile
@MarkTests.parametrize("Ellipse", (False, True))
def TestConicProof(Ellipse: bool) -> None:
    Model, _ = MakeConicCase(Ellipse, False)
    Expected, Values = MakeConicCase(Ellipse, True)
    Edited = ChangeProfile(Model, Expected)
    Output = BytesIO(b"untouched")
    for Forged in (
        ReplaceValue(Edited, source=Expected.source),
        ReplaceValue(Edited, metadata=Model.metadata),
    ):
        with ExpectError(ValueError, match="regenerated source"):
            _ = WriteDocument(
                Forged, Output, destination_format="solidworks.sldprt", values=Values
            )
        assert Output.getvalue() == b"untouched" and Output.tell() == 0
