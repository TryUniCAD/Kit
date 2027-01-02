from dataclasses import replace as Replace
from math import cos as Cosine, sin as SineAngle

from pytest import approx as Approx

from convert import open_document as OpenDocument
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryCurves import ArcGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.CapsuleReading.AssertCapDesign import AssertCapDesign
from tests.Convert.Solidworks.CapsuleWriting.CapsulePrepTests import PrepareProfile
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import (
    CapsuleEdges,
    KCapsuleInputs,
    MakeCapsuleDoc,
)


# the diameter retains the turn of a translated profile whose two centre heights round to exactly one metre
def ReadShortCap(Angle: float, Quick: bool, Geometry: bool) -> CadDocument:
    Source = MakeCapsuleDoc("Front")
    Edges = CapsuleEdges(PlaneVector(0.0, 1.0), 0.02, 0.0001, Angle)
    Profile = Replace(Source.sketches[0], entities=Edges)
    Original = Replace(Source, sketches=(Profile,))
    Payload, _ = PrepareProfile(Original, Quick)
    Document = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=Geometry
    )
    AssertCapDesign(Document, Original, KCapsuleInputs["Front"][-1] * 1000)
    Right = Document.sketches[0].entities[1].geometry
    assert isinstance(Right, ArcGeometry)
    assert Cosine(Right.start_angle) == Approx(SineAngle(Angle), abs=5e-16)
    assert (Document.brep is not None) == Geometry
    return Document
