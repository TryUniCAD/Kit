from dataclasses import replace as ReplaceValue
from struct import pack as PackBytes

from convert.adapters.solidworks.Core.Preparation.Readback.FindColdMm import (
    FindColdMm,
)
from interchange.Core.Common import FreezeMapping
from interchange.Features.FeatureKinds import NativeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.GeometryCurves import CircleGeometry, LineGeometry
from interchange.geometry.Models.Sketch import Sketch, SketchEntity
from interchange.geometry.Models.VectorPlane import PlaneVector


# untyped sketches expose only display lengths so the owning record settles each stored word
def ReadColdLength(Record: bytes, Display: float, Offset: float = 0.0) -> float:

    # a length counts only when its exact little endian metre word is in the record
    return FindColdMm(
        Display,
        lambda LengthValue: (
            PackBytes("<d", Offset + LengthValue * 0.001) in Record
            or LengthValue == Display == 0.0
        ),
    )


# lines store endpoints while a circle stores its centre and one point on its rim
def ReadColdShape(Record: bytes, Entity: SketchEntity) -> SketchEntity:
    Geometry = Entity.geometry
    Restored: LineGeometry | CircleGeometry
    if type(Geometry) is LineGeometry:
        Restored = LineGeometry(
            *(
                PlaneVector(
                    ReadColdLength(Record, Point.x), ReadColdLength(Record, Point.y)
                )
                for Point in (Geometry.start, Geometry.end)
            )
        )
    elif type(Geometry) is CircleGeometry:
        Center = PlaneVector(
            ReadColdLength(Record, Geometry.center.x),
            ReadColdLength(Record, Geometry.center.y),
        )
        Restored = CircleGeometry(
            Center, ReadColdLength(Record, Geometry.radius, Center.x * 0.001)
        )
    else:
        raise ValueError("SOLIDWORKS cold stock sketch requires lines or one circle")
    return ReplaceValue(
        Entity, geometry=Restored, attributes=FreezeMapping(), provenance=None
    )


# inferred joints and an unsized radius are reader views rather than authored relations
def ReadColdDraw(Original: Sketch, Owner: FeatureStep) -> Sketch:
    Definition = Owner.definition
    Record = (
        Definition.object_data.get("record_data")
        if type(Definition) is NativeFeature
        else None
    )
    if type(Record) is not bytes or Original.parameter_ids:
        raise ValueError("SOLIDWORKS cold stock sketch requires its native record")
    return ReplaceValue(
        Original,
        entities=tuple(ReadColdShape(Record, Entity) for Entity in Original.entities),
        constraints=tuple(
            ReplaceValue(Relation, attributes=FreezeMapping(), provenance=None)
            for Relation in Original.constraints
            if Relation.kind in ("horizontal", "vertical")
        ),
        attributes=FreezeMapping(),
        provenance=None,
    )
