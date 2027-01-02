from dataclasses import replace as Replace
from io import BytesIO
from math import tau as FullTurn
from pathlib import PureWindowsPath

from pytest import mark as MarkTests, raises as ExpectError

from convert.adapters.solidworks.Core.Preparation.Revolve.PrepareRevolve import (
    PrepareRevolve,
)
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureAngleRev import AngularRevolve
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.SharedRevolve.ReadRevCase import ReadRevCase


# moving both copies of a shared corner preserves closure while removing the required rectangular shape
def SkewContour(Document: CadDocument) -> CadDocument:
    (Sketch,) = Document.sketches
    First, Second, *Others = Sketch.entities
    assert isinstance(First.geometry, LineGeometry)
    assert isinstance(Second.geometry, LineGeometry)
    assert First.geometry.end == Second.geometry.start
    Corner = Replace(First.geometry.end, x=First.geometry.end.x + 1.0)
    Entities = (
        Replace(First, geometry=Replace(First.geometry, end=Corner)),
        Replace(Second, geometry=Replace(Second.geometry, start=Corner)),
        *Others,
    )
    return Replace(Document, sketches=(Replace(Sketch, entities=Entities),))


# isolated edits distinguish invalid selection and driver ownership from unsupported direction and side modes
def BreakRevCase(Document: CadDocument, Change: str) -> CadDocument:
    (Sketch,) = Document.sketches
    if Change == "contour":
        return SkewContour(Document)
    if Change == "turn":
        (Driver,) = Document.parameters
        Amount = Replace(Driver.value, value=FullTurn)
        return Replace(Document, parameters=(Replace(Driver, value=Amount),))
    if Change == "owner":
        Driver = Replace(Document.parameters[0], owner_id=Sketch.id)
        return Replace(Document, parameters=(Driver,))
    if Change == "selection":
        (Selection,) = Document.selections
        Parent, Selected = Selection.path
        Target = Replace(Selected, entity_id=Sketch.entities[0].id)
        return Replace(
            Document, selections=(Replace(Selection, path=(Parent, Target)),)
        )
    (Feature,) = Document.feature_timeline
    if Change == "join":
        Merged = Replace(Feature, operation=BooleanOp.KJoin)
        return Replace(Document, feature_timeline=(Merged,))
    Definition = Feature.definition
    assert isinstance(Definition, AngularRevolve)
    if Change == "sense":
        Altered = Replace(Definition, AxisDirection=SpaceVector(1.0, 0.0, 0.0))
    else:
        assert Change == "symmetric"
        Altered = Replace(Definition, SideMode="symmetric_full")
    return Replace(Document, feature_timeline=(Replace(Feature, definition=Altered),))


# neither principal support should turn an unsupported neutral edit into a plausible native archive
@MarkTests.parametrize("Plane", ("Right", "Top"))
@MarkTests.parametrize(
    "Change", ("contour", "owner", "selection", "sense", "symmetric", "turn", "join")
)
def TestRefuseRev(Plane: str, Change: str) -> None:
    Document, WrittenAt, Options = ReadRevCase(Plane)
    Candidate = BreakRevCase(Document, Change)
    Target = BytesIO()
    with ExpectError(ValueError):
        _ = PrepareRevolve(Candidate, Target, WrittenAt, Options)
    assert Target.getvalue() == b""


# the keyword stream retains the authored spelling even on a case-insensitive filesystem
@MarkTests.parametrize("Plane", ("Right", "Top"))
def TestRevNameCase(Plane: str) -> None:
    Document, WrittenAt, Options = ReadRevCase(Plane)
    Locator = Options.values["final_destination"]
    assert isinstance(Locator, str)
    PathValue = PureWindowsPath(Locator)
    Changed = str(PathValue.with_stem(PathValue.stem.lower()))
    assert Changed != Locator
    Settings = Replace(Options, values={**Options.values, "final_destination": Changed})
    Target = BytesIO()
    with ExpectError(ValueError, match="exact part name"):
        _ = PrepareRevolve(Document, Target, WrittenAt, Settings)
    assert Target.getvalue() == b""
