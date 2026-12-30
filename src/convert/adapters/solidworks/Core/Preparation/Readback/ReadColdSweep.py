from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.Readback.ColdPartDoc import (
    ColdPartDoc,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdDriver import (
    ReadColdDriver,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.SweepFeature import SweepFeature
from interchange.geometry.Models.GeometryCurves import ArcGeometry, CircleGeometry
from interchange.geometry.Models.Sketch import Sketch
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Parameter


# the section and path take their exact radius from their own dimension
def ReadColdSwept(
    Original: Sketch, Drivers: dict[str, Parameter]
) -> tuple[Sketch, Parameter]:
    if len(Original.parameter_ids) != 1 or len(Original.entities) != 1:
        raise ValueError("SOLIDWORKS cold sweep sketch requires one sized curve")
    (Curve,) = Original.entities
    Geometry = Curve.geometry
    Driver = ReadColdDriver(Drivers[Original.parameter_ids[0]], Original.id)
    Length = float(Driver.value.value)
    Restored: CircleGeometry | ArcGeometry
    if type(Geometry) is CircleGeometry and Geometry.center == PlaneVector(0.0, 0.0):
        Restored = ReplaceValue(Geometry, radius=Length / 2)
    elif type(Geometry) is ArcGeometry and Geometry.center == PlaneVector(
        0.0, Geometry.radius
    ):
        Restored = ReplaceValue(
            Geometry, center=PlaneVector(0.0, Length), radius=Length
        )
    else:
        raise ValueError("SOLIDWORKS cold sweep requires its origin circle and arc")
    return (
        ReplaceValue(
            Original,
            entities=(
                ReplaceValue(
                    Curve,
                    geometry=Restored,
                    attributes=FreezeMapping(),
                    provenance=None,
                ),
            ),
            constraints=tuple(
                ReplaceValue(Relation, attributes=FreezeMapping(), provenance=None)
                for Relation in Original.constraints
            ),
            attributes=FreezeMapping(),
            provenance=None,
        ),
        Driver,
    )


# a zero twist is the ordinary sweep state so only a real twist prevents reconstruction
def ReadColdSweep(Document: CadDocument, NameValue: str) -> CadDocument:
    (BodyValue,) = Document.bodies
    (Swept,) = (
        Feature
        for Feature in Document.feature_timeline
        if Feature.id == BodyValue.final_feature_id
    )
    Definition = Swept.definition
    if type(Definition) is not SweepFeature:
        raise ValueError("SOLIDWORKS cold sweep requires its actual final sweep")
    Owned = {Parameter.id: Parameter for Parameter in Document.parameters}
    Profiles = {Profile.id: Profile for Profile in Document.sketches}
    Settings = tuple(Owned.pop(SettingId) for SettingId in Swept.parameter_ids)
    if any(
        Setting.name != "TwistAngle" or Setting.value.value != 0 for Setting in Settings
    ) or set(Profiles) != {Swept.sketch_id, Definition.PathSketchId}:
        raise ValueError("SOLIDWORKS cold sweep has unsupported settings or sketches")
    Section, SectionSize = ReadColdSwept(Profiles[Swept.sketch_id or ""], Owned)
    PathSketch, PathSize = ReadColdSwept(Profiles[Definition.PathSketchId], Owned)
    Others = tuple(
        Parameter
        for Parameter in Owned.values()
        if Parameter.id not in (SectionSize.id, PathSize.id)
    )
    if len(Others) != 1 or Others[0].owner_id != BodyValue.id:
        raise ValueError("SOLIDWORKS cold sweep requires its one body density")
    return ColdPartDoc(
        Document,
        NameValue,
        (
            SectionSize,
            PathSize,
            ReplaceValue(Others[0], attributes=FreezeMapping(), provenance=None),
        ),
        (Section, PathSketch),
        (
            ReplaceValue(
                Swept,
                order=0,
                input_feature_ids=(),
                parameter_ids=(),
                attributes=FreezeMapping(),
                provenance=None,
            ),
        ),
        (ReplaceValue(BodyValue, name=Swept.name),),
    )
