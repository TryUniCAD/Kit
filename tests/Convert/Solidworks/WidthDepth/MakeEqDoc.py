from dataclasses import replace as ReplaceValue

from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.geometry.Models.GeometryCurves import PointGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Expression, Parameter, ParameterValue
from tests.Convert.Solidworks.PlainWriting.MakePlainDoc import MakePlainDoc

# the first two parts are measured and the others exist only for offline readback
KSizedCases = (
    ("WidthDepthSameLocator04", 39.125, 17.375, None),
    ("WidthDepthSameLocator04", 39.125, 17.375, 19.5625),
    ("WidthDepthOfflineGamma", 52.75, 23.625, None),
    ("WidthHeightOfflineDelta", 28.375, 41.25, 9.125),
)


# a missing depth selects the equation while the origin and sizes stay authored in both forms
def MakeEqDoc(
    NameValue: str, WidthValue: float, HeightValue: float, DepthLength: float | None
) -> CadDocument:
    Plain = MakePlainDoc(
        NameValue,
        ((0.0, 0.0), (WidthValue, 0.0), (WidthValue, HeightValue), (0.0, HeightValue)),
        WidthValue / 2.0 if DepthLength is None else DepthLength,
    )
    (SketchValue,) = Plain.sketches
    (DepthValue,) = Plain.parameters
    WidthDriver, HeightDriver = (
        Parameter(
            f"parameter/{LabelValue}",
            DriverName,
            ParameterValue(Distance, ValueKind.KLength, "mm"),
            ParameterRole.KDriving,
            owner_id=SketchValue.id,
        )
        for LabelValue, DriverName, Distance in (
            ("width", "D1", WidthValue),
            ("height", "D2", HeightValue),
        )
    )
    Datum = SketchEntity(
        "modeled-origin",
        GeometryKind.KPoint,
        PointGeometry(PlaneVector(0.0, 0.0)),
        construction=True,
        fixed=True,
    )
    Relations = (
        *(
            SketchRelation(
                f"relation/axis/{Index}", KindValue, (ConstraintRef(Entity.id),)
            )
            for Index, (Entity, KindValue) in enumerate(
                zip(SketchValue.entities, ("horizontal", "vertical") * 2, strict=True)
            )
        ),
        *(
            SketchRelation(
                f"relation/length/{Index}",
                "distance",
                (
                    ConstraintRef(SketchValue.entities[Index].id, "start"),
                    ConstraintRef(SketchValue.entities[Index].id, "end"),
                ),
                parameter_id=Driver.id,
            )
            for Index, Driver in enumerate((WidthDriver, HeightDriver))
        ),
        SketchRelation(
            "modeled-origin-coincidence",
            "coincident",
            (
                ConstraintRef(Datum.id),
                ConstraintRef(SketchValue.closed_profile_entity_ids[0][0], "start"),
            ),
        ),
    )
    if DepthLength is None:
        DepthValue = ReplaceValue(
            DepthValue,
            role=ParameterRole.KDerived,
            expression=Expression(
                f'"D1@{SketchValue.name}" / 2', (WidthDriver.id,), "solidworks"
            ),
        )
    return ReplaceValue(
        Plain,
        sketches=(
            ReplaceValue(
                SketchValue,
                entities=(*SketchValue.entities, Datum),
                constraints=Relations,
                parameter_ids=(WidthDriver.id, HeightDriver.id),
            ),
        ),
        parameters=(HeightDriver, DepthValue, WidthDriver),
    )
