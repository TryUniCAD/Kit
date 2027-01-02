from io import BytesIO
from math import pi as CirclePi, tau as FullTurn

from pytest import approx as Approx, mark as MarkTests

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PrepareOffPart import (
    PrepareOffPart,
)
from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface
from tests.Convert.Solidworks.OffsetSolids.AssertOffDesign import AssertOffDesign
from tests.Convert.Solidworks.PartConversion.ConicSolids.AssertSolid import AssertSolid
from tests.Convert.Solidworks.SharedOffset.ReadOffsetCase import ReadOffsetCase


# a reversed plane moves the whole boss while the extrusion still grows along the positive principal normal
@MarkTests.parametrize("Support", ("Front", "Top", "Right"))
@MarkTests.parametrize(
    "Variant", ("", "Edit", "Flip"), ids=("initial", "edited", "flipped")
)
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestOffSolid(Support: str, Variant: str, Quick: bool) -> None:
    Source, Epoch, Options = ReadOffsetCase(Support + Variant, Quick)
    Prepared = PrepareOffPart(Source, BytesIO(), Epoch, Options)
    Payload = Prepared.BytesValue
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Design = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=False
    )
    assert Design.brep is None and not Design.brep_payloads
    (Stock,) = Design.bodies
    assert Stock.topology.volume is None and Stock.topology.surface_area is None
    assert "solidworks.body_centroid_mm" not in Stock.attributes
    assert Design.support_planes == Document.support_planes
    assert Design.feature_timeline == Document.feature_timeline
    assert (
        Design.sketches == Document.sketches
        and Design.parameters == Document.parameters
    )
    assert Stock.final_feature_id == Document.bodies[0].final_feature_id
    Distance, Radius, Depth = (
        float(Entry.value.value) * {"m": 1000, "mm": 1}[Entry.value.unit]
        for Entry in Source.parameters
    )
    Signed = -Distance if (Support == "Top") != (Variant == "Flip") else Distance
    AssertOffDesign(Document, Source, Signed, Radius, Depth)
    Middle = Signed + Depth / 2
    Center, Extent = {
        "Front": ((0.0, 0.0, Middle), (Radius, Radius, Depth / 2)),
        "Top": ((0.0, Middle, 0.0), (Radius, Depth / 2, Radius)),
        "Right": ((Middle, 0.0, 0.0), (Depth / 2, Radius, Radius)),
    }[Support]
    Model = AssertSolid(
        Document,
        CirclePi * Radius**2 * Depth,
        FullTurn * Radius * (Radius + Depth),
        Center,
        Extent,
    )
    (Cylinder,) = (
        Entry for Entry in Model.surfaces if isinstance(Entry, CylinderSurface)
    )
    assert Cylinder.radius == Approx(Radius, abs=1e-10)
