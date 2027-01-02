from dataclasses import replace as Replace
from io import BytesIO

from pytest import raises as ExpectError

from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Core.Preparation.Pockets.PreparePocket import (
    PreparePocket,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import (
    KPocketCases,
    MakePocketCase,
    MakePocketDoc,
)


# refusal must preserve the caller destination even when the stock alone is writable
def RefusePocket(Document: CadDocument) -> None:
    Target = BytesIO(b"existing")
    Locator = "C:\\Kit\\Pockets\\" + str(Document.metadata["name"]) + ".SLDPRT"
    Options = WriteOptions(values={"final_destination": Locator})
    with ExpectError(ValueError):
        _ = PreparePocket(Document, Target, 1794700000, Options)
    assert Target.getvalue() == b"existing"


# neither a nominally identical depth nor a valid outline can substitute for the actual earlier stock
def TestCutOwners() -> None:
    Document = MakePocketDoc("SdkPocketA")
    Stock, Cutter = Document.feature_timeline
    for Broken in (
        Replace(Cutter, input_feature_ids=()),
        Replace(Cutter, sketch_id=Stock.sketch_id),
        Replace(Cutter, operation=BooleanOp.KCreate),
        Replace(Cutter, name=Stock.name),
    ):
        RefusePocket(Replace(Document, feature_timeline=(Stock, Broken)))
    Driver, Length, Radial = Document.parameters
    for Changed in (
        Replace(Driver, owner_id=Stock.id),
        Replace(Driver, value=Replace(Driver.value, value=3.0)),
    ):
        RefusePocket(Replace(Document, parameters=(Changed, Length, Radial)))
    Solid = Replace(Document.bodies[0], final_feature_id=Stock.id)
    RefusePocket(Replace(Document, bodies=(Solid,)))


# the radial and depth dimensions must not share an owner even if the driver ids are unique
def TestPocketAlias() -> None:
    Document = MakePocketDoc("SdkPocketA")
    Outline, Profile = Document.sketches
    Stock, Cutter = Document.feature_timeline
    Driver, Length, Radial = Document.parameters
    RefusePocket(
        Replace(
            Document,
            sketches=(Outline, Replace(Profile, id=Cutter.id)),
            feature_timeline=(Stock, Replace(Cutter, sketch_id=Cutter.id)),
            parameters=(Driver, Length, Replace(Radial, owner_id=Cutter.id)),
        )
    )


# a millimetre tangent may appear to leave a positive gap when converted to metres
def TestPocketTangent() -> None:
    Label = "SdkPocketFree"
    Model = KPocketCases[Label]._replace(
        Width=26.0, Height=33.0, Center=(2.0, 0.0), Radius=11.0
    )
    RefusePocket(MakePocketCase(Label, Model))


# a blind pocket must leave a real floor and advance along the stock normal
def TestPocketEnd() -> None:
    Label = "SdkPocketWideBeta"
    Limit = KPocketCases[Label].StockDepth
    for Depth in (0.0, Limit, Limit + 1):
        RefusePocket(MakePocketDoc(Label, Depth))
    Document = MakePocketDoc(Label)
    Stock, Cutter = Document.feature_timeline
    Bound = Cutter.definition
    assert isinstance(Bound, ExtrudeFeature)
    for Broken in (
        Replace(Bound, reversed=True),
        Replace(Bound, direction=SpaceVector(0.0, 0.0, -1.0)),
        Replace(Bound, end_condition=ExtrudeEnd.KThroughAll),
        Replace(Bound, second_length=Bound.length),
    ):
        Changed = Replace(Cutter, definition=Broken)
        RefusePocket(Replace(Document, feature_timeline=(Stock, Changed)))


# unconstrained circles may not cross a stock wall or quietly become construction geometry
def TestPocketWall() -> None:
    Document = MakePocketDoc("SdkPocketFree")
    Outline, Profile = Document.sketches
    (Entity,) = Profile.entities
    Curve = Entity.geometry
    assert isinstance(Curve, CircleGeometry)
    Outside = Replace(Curve.center, x=KPocketCases["SdkPocketFree"].Width / 2)
    for Broken in (
        Replace(Entity, geometry=Replace(Curve, center=Outside)),
        Replace(Entity, construction=True),
    ):
        Changed = Replace(Profile, entities=(Broken,))
        RefusePocket(Replace(Document, sketches=(Outline, Changed)))


# radial dimensions must describe the actual size and reference a fixed centre on their own circle
def TestToolDrive() -> None:
    Document = MakePocketDoc("SdkPocketA")
    Outline, Profile = Document.sketches
    Fixed, Radial = Profile.constraints
    for Rules in ((Radial,), (Fixed, Replace(Radial, kind="diameter"))):
        Changed = Replace(Profile, constraints=Rules)
        RefusePocket(Replace(Document, sketches=(Outline, Changed)))
    Driver, Length, Radius = Document.parameters
    Wrong = Replace(Radius, owner_id=Outline.id)
    RefusePocket(Replace(Document, parameters=(Driver, Length, Wrong)))


# distinct millimetre driver values can round to the same metre length
def TestPocketRadial() -> None:
    Label = "SdkPocketA"
    Model = KPocketCases[Label]._replace(Radius=7.8203125)
    Document = MakePocketCase(Label, Model)
    Driver, Length, Radial = Document.parameters
    Wrong = Replace(Radial, value=Replace(Radial.value, value=7.820312500000001))
    RefusePocket(Replace(Document, parameters=(Driver, Length, Wrong)))


# valid geometry cannot grant permission to prepare a different document or configuration
def TestPocketPath() -> None:
    Document = MakePocketDoc("SdkPocketFree")
    Target = BytesIO(b"existing")
    Options = WriteOptions(
        values={"final_destination": r"C:\Kit\Pockets\SdkPocketFree.SLDPRT"}
    )
    with ExpectError(ValueError, match="configuration"):
        _ = PreparePocket(
            Document, Target, 1794700000, Replace(Options, configuration="Missing")
        )
    Other = WriteOptions(values={"final_destination": r"C:\Kit\Pockets\Other.SLDPRT"})
    with ExpectError(ValueError, match="basename"):
        _ = PreparePocket(Document, Target, 1794700000, Other)
    assert Target.getvalue() == b"existing"
