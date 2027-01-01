from dataclasses import replace as ReplaceValue
from math import pi as CirclePi, tau as FullTurn

from pytest import approx as Approx

from interchange.brep.Surfaces.BrepSurfaces import CylinderSurface
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.OffsetEdits.AssertOffEdit import AssertOffEdit
from tests.Convert.Solidworks.PartConversion.ConicSolids.AssertSolid import AssertSolid
from tests.Convert.Solidworks.PartConversion.Preview.ReadPreview import ReadPreview


# translating a plane changes the centre and bounds without changing the positive extrusion direction or radius
def PreviewOffEdit(
    Document: CadDocument, Support: str, Signed: float, Radius: float, Depth: float
) -> None:
    AssertOffEdit(Document, Support, Signed, Radius, Depth)
    Principal, Carrier = Document.support_planes
    Frame = Carrier.transform
    assert Frame.x_axis == Principal.transform.x_axis
    assert Frame.y_axis == Principal.transform.y_axis
    assert Frame.z_axis == Principal.transform.z_axis
    Point = Frame.origin
    Middle = Signed + Depth / 2
    Origin, Centre, Extent = {
        "Front": ((0.0, 0.0, Signed), (0.0, 0.0, Middle), (Radius, Radius, Depth / 2)),
        "Top": ((0.0, Signed, 0.0), (0.0, Middle, 0.0), (Radius, Depth / 2, Radius)),
        "Right": ((Signed, 0.0, 0.0), (Middle, 0.0, 0.0), (Depth / 2, Radius, Radius)),
    }[Support]
    assert (Point.x, Point.y, Point.z) == Approx(Origin, abs=1e-10)
    Preview = ReadPreview(Document)
    Model = AssertSolid(
        ReplaceValue(Document, brep=Preview.Model, bodies=Preview.Bodies),
        CirclePi * Radius**2 * Depth,
        FullTurn * Radius * (Radius + Depth),
        Centre,
        Extent,
    )
    (Cylinder,) = (
        Entry for Entry in Model.surfaces if isinstance(Entry, CylinderSurface)
    )
    assert Cylinder.radius == Approx(Radius, abs=1e-10)
