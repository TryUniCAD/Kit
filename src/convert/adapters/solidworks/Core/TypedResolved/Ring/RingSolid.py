from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.TypedResolved.Ring.RingSection import RingSection
from convert.Geometry.Revolve.FullPolySweep import BuildFullSweep
from convert.Geometry.Revolve.SweepMetrics import MeasureFullTurn
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.Transform import KAxisX, KAxisZ, KTransformIdentity
from interchange.Records.RecordTopology import TopologyCounts


# sweeping the radial section preserves the through bore and both planar annuli without changing the editable extrusion
def RingSolid(Design: CadDocument) -> CadDocument:
    (Result,) = Design.bodies
    (Profile,) = Design.sketches
    (Feature,) = Design.feature_timeline
    (Plane,) = (
        Value for Value in Design.support_planes if Value.id == Profile.support_plane_id
    )
    Definition = Feature.definition
    if (
        Design.units != UnitSystem.KMillimeter
        or Plane.transform != KTransformIdentity
        or Profile.id != Feature.sketch_id
        or Feature.id != Result.final_feature_id
        or Feature.operation != BooleanOp.KCreate
        or not isinstance(Definition, ExtrudeFeature)
        or Definition.length is None
        or Definition.length.unit != "mm"
        or type(Definition.length.value) not in (int, float)
        or Definition.direction not in (None, KAxisZ)
        or Definition
        != ExtrudeFeature(Definition.length, direction=Definition.direction)
    ):
        raise ValueError("the annular solid requires a forward blind front boss")
    Depth = float(Definition.length.value)
    if not Depth > 0.0:
        raise ValueError("the annular solid requires a positive depth")
    Center, Inner, Outer = RingSection(Profile)
    Meridian = ((Inner, 0.0), (Outer, 0.0), (Outer, Depth), (Inner, Depth))
    Shape = BuildFullSweep(Result.id, Meridian, Center, KAxisZ, KAxisX)
    Volume, Surface, Bounds = MeasureFullTurn(Meridian, Center, KAxisZ, KAxisX)
    Counts = TopologyCounts(
        len(Shape.bodies),
        len(Shape.shells),
        len(Shape.faces),
        len(Shape.edges),
        len(Shape.vertices),
        Volume,
        Surface,
        Bounds,
        True,
    )
    Properties = FreezeMapping(
        {
            **Result.attributes,
            "solidworks.body_centroid_mm": (Center.x, Center.y, Depth / 2.0),
        }
    )
    Final = ReplaceValue(Result, topology=Counts, attributes=Properties)
    return ReplaceValue(Design, bodies=(Final,), brep=Shape)
