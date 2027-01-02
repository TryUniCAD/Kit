from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleNum import (
    ReadStyleNum,
)
from convert.Commands.Qualified.Capsules.CapInput import KCapPoints
from convert.Commands.Qualified.Capsules.NativeCapInput import CheckCapScale
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from convert.Commands.Qualified.SetPartSizes import SizeFeature, SizeParameter
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem


# the blind length and its driver must change together without rewriting the original sketch or source evidence
def SetCapDepth(Document: CadDocument, Changes: Mapping[str, float]) -> CadDocument:
    if not isinstance(CastValue(object, Changes), Mapping):
        raise TypeError("Capsule depth requires a mapping of parameter IDs")
    Locator = Document.metadata.get(KPartLocator)
    if type(Locator) is not str or Document.units != UnitSystem.KMillimeter:
        raise ValueError(
            "Capsule edits require the original locator and millimetre projection"
        )
    (Driver,) = Document.parameters
    (Creator,) = Document.feature_timeline
    Updates = dict(Changes)
    if Driver.value.unit != "mm" or Updates.keys() != {Driver.id}:
        raise ValueError("Select the sole capsule depth parameter in millimetres")
    Depth = ReadStyleNum(Updates[Driver.id], "Capsule depth")
    if Depth <= 0.0:
        raise ValueError("Capsule depth must be positive")
    Points = Document.metadata.get(KCapPoints)
    CheckCapScale(PartDesign(Document, Locator), Points)
    Changed = SizeParameter(Driver, {Driver.id: Depth})
    Feature = SizeFeature(Creator, {Driver.id: Driver}, {Driver.id: Changed})
    Edited = ReplaceValue(Document, parameters=(Changed,), feature_timeline=(Feature,))
    CheckCapScale(PartDesign(Edited, Locator), Points)
    return Edited
