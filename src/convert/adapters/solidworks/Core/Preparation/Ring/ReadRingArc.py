from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.Validation.ReadRingPoint import (
    ReadRingPoint,
)
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import CircleGeometry, PointGeometry
from interchange.geometry.Models.Sketch import ConstraintRef, SketchEntity
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordParameter import Parameter


# a label belongs to its actual radius constraint even when the authored parameter and geometry orders differ
def ReadRingArc(
    DocumentValue: CadDocument, Center: SketchEntity, Member: SketchEntity
) -> tuple[CircleInput, Parameter]:
    Profile = DocumentValue.sketches[0]
    (Relation,) = (
        RuleValue
        for RuleValue in Profile.constraints
        if RuleValue.kind == "radius"
        and RuleValue.references == (ConstraintRef(Member.id),)
    )
    (Driver,) = (
        Param for Param in DocumentValue.parameters if Param.id == Relation.parameter_id
    )
    Geometry = Member.geometry
    if (
        Member.kind != GeometryKind.KCircle
        or type(Geometry) is not CircleGeometry
        or type(Center.geometry) is not PointGeometry
        or Geometry.center != Center.geometry.point
        or Member.construction is not False
        or Member.fixed is not False
        or Member.attributes != {"solidworks.center_sketch_entity_id": Center.id}
        or type(Geometry.radius) not in (int, float)
        or type(Driver.value.value) not in (int, float)
        or Driver.value.value != Geometry.radius
    ):
        raise ValueError(
            "the ring requires whole driven circles with the same explicit centre"
        )
    PointX, PointY = ReadRingPoint((Geometry.center.x, Geometry.center.y))
    Radius = ReadLength(Driver.value)
    return CircleInput((PointX * 0.001, PointY * 0.001), Radius, 19000), Driver
