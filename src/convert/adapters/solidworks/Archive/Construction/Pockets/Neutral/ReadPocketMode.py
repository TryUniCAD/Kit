from typing import Literal

from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.IsCircDiameter import (
    IsCircDiameter,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from interchange.geometry.Models.Sketch import Sketch
from interchange.Records.RecordParameter import Parameter


# free circles must remain editable without acquiring a centre fix or an invented radial dimension
def ReadPocketMode(
    Profile: Sketch, Circle: CircleInput, Radial: Parameter | None, RadiusMm: float
) -> Literal["radius", "diameter"] | None:
    if Radial is None:
        if Profile.constraints:
            raise ValueError("a free pocket circle must have no relations")
        return None
    if any(
        Relation.provenance is not None
        or Relation.driving is not True
        or Relation.suppressed is not False
        for Relation in Profile.constraints
    ):
        raise ValueError("pocket relations must be active and free of source state")
    IsDiameter = IsCircDiameter(Profile, Profile.entities[0].id, Radial.id)
    if len({Relation.id for Relation in Profile.constraints}) != 2:
        raise ValueError("pocket radial and centre relations require distinct ids")
    Factor = 2 if IsDiameter else 1
    if (
        Radial.value.unit != "mm"
        or Radial.value.value != RadiusMm * Factor
        or ReadLength(Radial.value) != Circle.RadiusValue * Factor
    ):
        raise ValueError("pocket radial dimension disagrees with its actual circle")
    return "diameter" if IsDiameter else "radius"
