from dataclasses import replace as ReplaceValue
from io import BytesIO
from math import inf as Infinity

from pytest import raises as ExpectError

from convert import write_document as WriteDocument
from convert.adapters.registry.RegistryErrors import NotFoundError
from convert.api.EditPartSizes import EditPartSizes
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Solidworks.CapsuleEdits.ReadCapEdit import ReadCapEdit
from tests.Convert.Solidworks.CapsuleEdits.RefuseCapEdit import RefuseCapEdit
from tests.Convert.Solidworks.CapsuleReading.CapReadOptions import CapReadOptions
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import MakeCapsuleDoc


# a valid replacement contour still changes the joins and centres outside the permitted depth edit
def TestCapShape() -> None:
    Original = ReadCapEdit("Top", UnitSystem.KMeter, True, False)
    (Driver,) = Original.parameters
    Edited = EditPartSizes(Original, {Driver.id: 16.25})
    (Profile,) = Edited.sketches
    (Creator,) = Edited.feature_timeline
    Definition = Creator.definition
    assert isinstance(Definition, ExtrudeFeature)
    Backward = ReplaceValue(Creator, definition=ReplaceValue(Definition, reversed=True))
    Other = MakeCapsuleDoc("Front", UnitsValue=UnitSystem.KMillimeter)
    Changed = tuple(
        ReplaceValue(Entry, geometry=Alternate.geometry)
        for Entry, Alternate in zip(
            Profile.entities, Other.sketches[0].entities, strict=True
        )
    )
    RefuseCapEdit(
        ReplaceValue(Edited, sketches=(ReplaceValue(Profile, entities=Changed),))
    )
    RefuseCapEdit(ReplaceValue(Edited, feature_timeline=(Backward,)))
    Resized = EditPartSizes(Edited, {Driver.id: 21.375})
    RefuseCapEdit(ReplaceValue(Edited, feature_timeline=Resized.feature_timeline))


# only the independent depth identifier accepts a finite positive length on either side of projection
def TestCapRanges() -> None:
    Original = ReadCapEdit("Front", UnitSystem.KMeter, False, False)
    (Driver,) = Original.parameters
    Edited = EditPartSizes(Original, {Driver.id: 16.5})
    Invalid: tuple[dict[str, float], ...] = (
        {},
        {Driver.id: 14.25, Driver.name: 8.5},
        {Driver.id: True},
        {Driver.id: -1.0},
        {Driver.id: 0.0},
        {Driver.id: 1e-12},
        {Driver.id: Infinity},
    )
    for Document in (Original, Edited):
        Before = Document.to_json()
        for Changes in Invalid:
            with ExpectError(ValueError):
                _ = EditPartSizes(Document, Changes)
        assert Document.to_json() == Before


# changing the depth does not qualify the portable projection for native publication
def TestCapExport() -> None:
    Original = ReadCapEdit("Top", UnitSystem.KMillimeter, True, True)
    Edited = EditPartSizes(Original, {Original.parameters[0].id: 19.25})
    Options = CapReadOptions(
        MakeCapsuleDoc("Top", UnitsValue=UnitSystem.KMillimeter), True
    )
    Output = BytesIO(b"untouched")
    with ExpectError(NotFoundError, match="does not support the destination"):
        _ = WriteDocument(
            Edited,
            Output,
            destination_format="solidworks.sldprt",
            allow_carrier=False,
            values=Options.values,
        )
    assert Output.getvalue() == b"untouched" and Output.tell() == 0
