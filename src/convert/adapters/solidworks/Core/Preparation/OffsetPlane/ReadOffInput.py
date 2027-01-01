from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.OffsetPlane.ProjectOffRef import (
    ProjectOffRef,
)
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.ReadOffDrive import (
    ReadOffDrive,
)
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.ReadOffSteps import (
    ReadOffSteps,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ColdPartDoc import (
    ColdPartDoc,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdCircle import (
    ReadColdCircle,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryCurves import CircleGeometry


# complete stream comparison needs a fresh design with both the principal support and the translated sketch carrier
def ReadOffInput(DocumentValue: CadDocument, NameValue: str) -> CadDocument:
    DocumentValue.assert_valid()
    if (
        len(DocumentValue.configurations) != 1
        or len(DocumentValue.parameters) != 3
        or DocumentValue.assembly is not None
        or DocumentValue.materials
        or DocumentValue.meshes
        or DocumentValue.brep_payloads
    ):
        raise ValueError("SOLIDWORKS offset readback requires one ordinary part")
    (SketchValue,) = DocumentValue.sketches
    (BodyValue,) = DocumentValue.bodies
    Datum, Profile, Creator = ReadOffSteps(DocumentValue, SketchValue)
    Offset, Principal, Distance = ProjectOffRef(DocumentValue, Datum)
    Radial, Radius = ReadOffDrive(DocumentValue.parameters, Profile, "radius")
    Display, Depth = ReadOffDrive(DocumentValue.parameters, Creator, "length")
    (Circle,) = SketchValue.entities
    Definition = Creator.definition
    if (
        type(Definition) is not ExtrudeFeature
        or Definition.length != Display.value
        or type(Circle.geometry) is not CircleGeometry
        or Circle.geometry.radius != Radial.value.value
        or SketchValue.attributes.get("native_point_metres")
        != ((0.0, 0.0), (Radius.value.value, 0.0))
    ):
        raise ValueError(
            "SOLIDWORKS offset circle or boss differs from its driving length"
        )
    Sketch, Driver = ReadColdCircle(SketchValue, (Radial,))
    Extrusion = ReplaceValue(
        Creator,
        order=1,
        input_feature_ids=(Offset.id,),
        definition=ReplaceValue(Definition, length=Depth.value),
        provenance=None,
        attributes=FreezeMapping(),
    )
    Design = ColdPartDoc(
        DocumentValue,
        NameValue,
        (Distance, Driver, Depth),
        (Sketch,),
        (Offset, Extrusion),
        (ReplaceValue(BodyValue, name=Extrusion.name),),
    )
    return ReplaceValue(Design, support_planes=(Principal, *Design.support_planes))
