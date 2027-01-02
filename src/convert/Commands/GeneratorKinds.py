from interchange.Features.Mirrors.BoundMirror import BoundMirror
from interchange.Features.Offsets.FaceOffset import FaceOffset
from interchange.Features.Distance.DistanceCut import DistanceCut
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureAngleRev import AngularRevolve
from interchange.Features.FeatureBoundPlane import BoundDatum
from interchange.Features.FeatureBoundScale import BoundScale
from interchange.Features.FeatureDistExt import DistanceExtrude
from interchange.Features.FeatureKinds import CombineFeature
from interchange.Features.FeaturePlaneExt import PlaneExtrude
from interchange.Features.FeaturePlaneRev import PlaneRevolve
from interchange.Features.SweepFeature import SweepFeature

# body generation must distinguish profile based creation from operations that require existing geometry
KCreatorTypes = (DistanceExtrude, PlaneExtrude, AngularRevolve, PlaneRevolve)

# typed definitions need an authoritative feature kind association to prevent mislabeled history
KDefinitionKinds: dict[type[object], FeatureKind] = {
    DistanceExtrude: FeatureKind.KExtrusion,
    DistanceCut: FeatureKind.KExtrusion,
    PlaneExtrude: FeatureKind.KExtrusion,
    AngularRevolve: FeatureKind.KRevolution,
    PlaneRevolve: FeatureKind.KRevolution,
    SweepFeature: FeatureKind.KSweep,
    BoundDatum: FeatureKind.KReference,
    BoundScale: FeatureKind.KScale,
    FaceOffset: FeatureKind.KOffset,
    BoundMirror: FeatureKind.KMirror,
    CombineFeature: FeatureKind.KBoolean,
}
