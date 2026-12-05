from typing import Mapping as TypeMap
from math import isfinite as IsFinite

from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Mirrors.BoundMirror import BoundMirror
from interchange.geometry.Models.Selection import Selection
from interchange.Records.RecordParameter import Parameter


# validation resolves the same live mirror controls used by strict geometry projection
def GetMirrorValues(
    Feature: FeatureStep,
    Definition: BoundMirror,
    Parameters: TypeMap[str, Parameter],
    Selections: TypeMap[str, Selection],
) -> None:
    if Feature.kind != FeatureKind.KMirror or Feature.operation is not None:
        raise ValueError(
            "bound mirror requires mirror kind without a boolean operation"
        )
    for Identity in (Definition.BodySelectionId, Definition.PlaneSelectionId):
        if Identity not in Feature.selection_ids or Identity not in Selections:
            raise ValueError("mirror selection is missing or unlinked")
    Plane = Selections[Definition.PlaneSelectionId]
    if Plane.point is None:
        raise ValueError("mirror requires a defining plane origin and normal")
    if (Plane.point.x, Plane.point.y, Plane.point.z) != (
        0.0,
        0.0,
        0.0,
    ) or Plane.query.get("normal") != (1.0, 0.0, 0.0):
        raise ValueError("bounded mirror requires the component yz plane")
    for Identity in (Definition.CountParameterId, Definition.StitchParameterId):
        Value = Parameters.get(Identity)
        if (
            Value is None
            or Value.owner_id != Feature.id
            or Identity not in Feature.parameter_ids
        ):
            raise ValueError("mirror parameter is missing or unowned")
        if (
            isinstance(Value.value.value, bool)
            or not isinstance(Value.value.value, (int, float))
            or not IsFinite(Value.value.value)
        ):
            raise ValueError("mirror parameter is not finite numeric state")
    Count = Parameters[Definition.CountParameterId].value
    Stitch = Parameters[Definition.StitchParameterId].value
    if Count.kind != ValueKind.KNumber or Count.unit or Count.value != 2:
        raise ValueError("mirror count must retain original and reflected instances")
    if (
        Stitch.kind != ValueKind.KLength
        or Stitch.unit != "mm"
        or isinstance(Stitch.value, bool)
        or not isinstance(Stitch.value, (int, float))
        or Stitch.value <= 0
    ):
        raise ValueError("mirror stitch tolerance must be positive length")
