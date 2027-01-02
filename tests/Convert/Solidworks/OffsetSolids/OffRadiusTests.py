from dataclasses import replace as Replace
from io import BytesIO

from pytest import mark as MarkTests

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PrepareOffPart import (
    PrepareOffPart,
)
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from tests.Convert.Solidworks.SharedOffset.ReadOffsetCase import ReadOffsetCase


# division by a thousand loses one step here while the unchanged display reconstructs the exact stored radius
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestOffRadius(Quick: bool) -> None:
    Source, Epoch, Options = ReadOffsetCase("Front", Quick)
    Radius = 0.12517261505126953
    Native = Radius * 0.001
    assert Radius / 1000 != Native and Native / 0.001 == Radius
    assert round(Radius, 16) != Radius
    (Profile,) = Source.sketches
    (Entity,) = Profile.entities
    Curve = Entity.geometry
    assert isinstance(Curve, CircleGeometry)
    Changed = Replace(Entity, geometry=Replace(Curve, radius=Radius))
    Distance, Driver, Depth = Source.parameters
    Updated = Replace(Driver, value=Replace(Driver.value, value=Radius))
    Document = Replace(
        Source,
        sketches=(Replace(Profile, entities=(Changed,)),),
        parameters=(Distance, Updated, Depth),
    )
    Prepared = PrepareOffPart(Document, BytesIO(), Epoch, Options)
    for Geometry in (False, True):
        Reopened = OpenDocument(
            Prepared.BytesValue,
            source_format="solidworks.sldprt",
            include_brep=Geometry,
        )
        Actual = Reopened.sketches[0].entities[0].geometry
        assert isinstance(Actual, CircleGeometry)
        assert Actual.radius == Radius
        (Radial,) = (
            Entry
            for Entry in Reopened.parameters
            if Entry.attributes["dimension_kind"] == "radius"
        )
        assert Radial.attributes["native_value"] == Native
        assert (Reopened.brep is not None) == Geometry
