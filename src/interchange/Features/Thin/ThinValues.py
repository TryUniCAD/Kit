from math import hypot as Hypot, isfinite as IsFinite
from typing import Mapping as TypeMap

from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Thin.FeatureThinExt import ThinExtrude
from interchange.Features.PlaneExtFrame import GetExtFrame
from interchange.Features.Thin.ThinParams import GetThinParams
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.Records.RecordParameter import Parameter


# an open profile and current live controls define the wall independently of saved solid geometry
def GetThinValues(
    StepValue: FeatureStep,
    Definition: ThinExtrude,
    Parameters: TypeMap[str, Parameter],
    Sketches: TypeMap[str, Sketch],
    Frames: TypeMap[str, SupportPlane],
) -> tuple[Transform, LineGeometry, float, float, float]:
    Depth, Width, _ = GetThinParams(StepValue, Definition, Parameters)
    Profile = Sketches.get(StepValue.sketch_id or "")
    if Profile is None or Profile.suppressed or Profile.closed_profile_entity_ids:
        raise ValueError("thin extrusion requires its actual open sketch")
    Frame = Frames.get(Profile.support_plane_id)
    if Frame is None:
        raise ValueError("thin extrusion requires its actual support frame")
    _ = GetExtFrame(Frame.transform)
    Entities = tuple(
        Entity for Entity in Profile.entities if Entity.id == Definition.ProfileEntityId
    )
    if (
        len(Entities) != 1
        or Entities[0].construction
        or not isinstance(Entities[0].geometry, LineGeometry)
    ):
        raise ValueError("thin extrusion requires one selected nonconstruction line")
    LineValue = Entities[0].geometry
    Values = (LineValue.start.x, LineValue.start.y, LineValue.end.x, LineValue.end.y)
    if (
        not all(IsFinite(Value) for Value in Values)
        or Hypot(
            LineValue.end.x - LineValue.start.x, LineValue.end.y - LineValue.start.y
        )
        == 0
    ):
        raise ValueError("thin extrusion profile must be a finite nonzero line")
    Lower, Upper = (-Depth, 0.0) if Definition.AxialReversed else (0.0, Depth)
    return Frame.transform, LineValue, Width, Lower, Upper
