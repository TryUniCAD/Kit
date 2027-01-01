from dataclasses import replace as ReplaceValue

from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.Planes.ProjectOffsetPlane import ProjectOffset
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdRectangle import (
    KCacheStation,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Conics.BuildConic import (
    CircleBody,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.SweepSolid import (
    HasPartStamp,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.ProveOffset import (
    ProveOffset,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import CircleGeometry


# original saves and physical body caches keep their existing readers even when they contain similar plane records
def IsOffsetPart(Model: NativeModel, Archive: SldprtArchive) -> bool:
    return (
        Model.active_configuration_id == 0
        and len(Model.operations) == len(Model.sketches) == 1
        and Model.operations[0].kind == "join"
        and any(not Plane.principal for Plane in Model.planes)
        and not any(KCacheStation.fullmatch(Record.name) for Record in Archive.records)
        and HasPartStamp(Archive)
    )


# translating the sketch frame moves the whole solid while the extrusion always grows along the original normal
def WithOffSolid(Bound: CadDocument, Design: CadDocument) -> CadDocument:
    (BodyValue,) = Bound.bodies
    (Sketch,) = Design.sketches
    (Entity,) = Sketch.entities
    (Carrier,) = (
        Plane for Plane in Design.support_planes if Plane.id == Sketch.support_plane_id
    )
    Geometry = Entity.geometry
    Definition = Design.feature_timeline[-1].definition
    if (
        type(Geometry) is not CircleGeometry
        or type(Definition) is not ExtrudeFeature
        or Definition.length is None
    ):
        raise ValueError(
            "generated offset solid requires the proven circular extrusion"
        )
    Length = Definition.length
    Depth = RequireScalar(Length.value) / (0.001 if Length.unit == "m" else 1.0)
    Model, Summary, Centre = CircleBody(
        BodyValue.id, Carrier.transform, Geometry, 0.0, Depth
    )
    if Model.validate(frozenset((BodyValue.id,))):
        raise ValueError("invalid generated offset solid")
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    Result = ReplaceValue(BodyValue, topology=Summary, attributes=Attributes)
    return ReplaceValue(Bound, bodies=(Result,), brep=Model)


# strict design reads require the same complete evidence as solids while partial reads retain source refusals
def ReadOffset(
    Document: CadDocument,
    Model: NativeModel,
    Archive: SldprtArchive,
    Settings: ReadOptions,
) -> CadDocument:
    try:
        Bound, Design = ProveOffset(Document, Archive)
        return WithOffSolid(Bound, Design) if Settings.include_brep else Bound
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Settings.strict:
            raise SldprtFormatError(
                "Generated offset plane has no proven design or solid"
            ) from ErrorInfo
        return ProjectOffset(Document, Model, Archive)
