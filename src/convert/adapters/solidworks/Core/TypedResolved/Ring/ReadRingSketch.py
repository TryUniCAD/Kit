from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.Ring.ReadRingCenter import (
    ReadRingCenter,
)
from convert.adapters.solidworks.Core.TypedResolved.Ring.ReadRingLength import (
    ReadRingLength,
)
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import CircleGeometry, PointGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.Records.RecordParameter import Parameter


# the fresh profile keeps the inner loop first while its named radius drivers retain native value order
def ReadRingSketch(
    Profile: ArchiveNode, PlaneId: str
) -> tuple[Sketch, tuple[Parameter, Parameter]]:
    Profile = RequireNative(Profile, "moProfileFeature_c")
    SketchValue = RequireNative(Profile.FieldsValue.get("pd_f80"), "sgSketch")
    SketchId = f"sldprt:sketch:{NativeNodeId(Profile)}"
    Creation, Center = ReadRingCenter(SketchValue)
    Point = SketchEntity(
        f"{SketchId}:point:{Creation}",
        GeometryKind.KPoint,
        PointGeometry(Center),
        construction=True,
        fixed=True,
    )
    Drivers = ReadRingLength(SketchValue, SketchId, Center)
    Entities = [Point]
    Constraints = [
        SketchRelation(f"{Point.id}:fix", "fixed", (ConstraintRef(Point.id),))
    ]
    for Member, Driver in ((2, Drivers[1]), (1, Drivers[0])):
        Entity = SketchEntity(
            f"{SketchId}:circle:{Member}",
            GeometryKind.KCircle,
            CircleGeometry(Center, RequireScalar(Driver.value.value)),
            attributes={"solidworks.center_sketch_entity_id": Point.id},
        )
        Entities.append(Entity)
        Constraints.append(
            SketchRelation(
                f"{Entity.id}:radius", "radius", (ConstraintRef(Entity.id),), Driver.id
            )
        )
    Result = Sketch(
        SketchId,
        ReadNativeName(Profile),
        PlaneId,
        tuple(Entities),
        tuple(Constraints),
        tuple(Driver.id for Driver in Drivers),
        tuple((Entity.id,) for Entity in Entities[1:]),
    )
    return Result, Drivers
