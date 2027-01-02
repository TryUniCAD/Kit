from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from math import isfinite as IsFinite
from typing import cast as CastValue

from convert.Commands.Qualified.Conics.BindProfile import BindProfile
from convert.Commands.Qualified.Conics.ReadProfile import KOriginalProfile, ReadProfile
from convert.Commands.Qualified.SetPartSizes import SetPartSizes
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector


# only the original signed geometry and circle convention are extra state and every field must survive regeneration
def OriginalProfile(
    Document: CadDocument, Current: dict[str, float | bool]
) -> dict[str, float | bool]:
    if KOriginalProfile not in Document.metadata:
        return Current
    RawValue = Document.metadata[KOriginalProfile]
    if not isinstance(RawValue, Mapping):
        raise ValueError("The original conic must be an object")
    Values = CastValue(Mapping[str, object], RawValue)
    if (
        set(Values) != set(Current)
        or any(
            (
                type(Value) is not bool
                if Field == "diameter"
                else type(Value) is not float or not IsFinite(Value)
            )
            for Field, Value in Values.items()
        )
        or Values == Current
    ):
        raise ValueError("Invalid original conic fields")
    return dict(CastValue(Mapping[str, float | bool], Values))


# a circle radius belongs to its measured driver whereas the ellipse radii and orientation belong to its sketch
def ProfileBaseline(
    Document: CadDocument, Recorded: Mapping[str, float]
) -> CadDocument:
    Values = OriginalProfile(Document, ReadProfile(Document))
    Center = PlaneVector(Values["center_x"], Values["center_y"])
    Metadata = dict(Document.metadata)
    del Metadata[KOriginalProfile]
    Source = ReplaceValue(Document, metadata=FreezeMapping(Metadata))
    if "diameter" in Values:
        IsDiameter = CastValue(bool, Values["diameter"])
        (RadialId,) = Document.sketches[0].parameter_ids
        Radius = Recorded[RadialId] / (2 if IsDiameter else 1)
        Restored = BindProfile(Source, CircleGeometry(Center, Radius), IsDiameter)
    else:
        Ellipse = EllipseGeometry(
            Center,
            PlaneVector(Values["axis_x"], Values["axis_y"]),
            Values["major_radius"],
            Values["minor_radius"],
        )
        Restored = BindProfile(Source, Ellipse, None)
    Original = SetPartSizes(Restored, Recorded)
    if ReadProfile(Original) != Values:
        raise ValueError("The original conic could not be reconstructed")
    return Original
