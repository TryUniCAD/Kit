from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.ProjectCapsule import (
    ProjectCapsule,
)
from convert.adapters.solidworks.Core.Preparation.Capsules.ReadCapStep import (
    ReadCapStep,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ColdPartDoc import (
    ColdPartDoc,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem


# depth edits must preserve every displayed coordinate and identity while discarding archive state from the authenticated read
def ReadCapInput(Document: CadDocument, NameValue: str) -> CadDocument:
    Document.assert_valid()
    (Profile,) = Document.sketches
    (Driver,) = Document.parameters
    (BodyValue,) = Document.bodies
    Native = Driver.attributes.get("native_value")
    if (
        len(Document.configurations) != 1
        or Document.units != UnitSystem.KMillimeter
        or "solidworks.capsule_points_m" not in Profile.attributes
        or Driver.attributes.get("dimension_kind") != "length"
        or Driver.attributes.get("native_unit") != "m"
        or Driver.attributes.get("native_role") != "driving"
        or Driver.value.unit != "mm"
        or type(Native) is not float
        or Driver.value.value != Native / 0.001
    ):
        raise ValueError(
            "SOLIDWORKS capsule edits require a generated millimetre read and its driving depth"
        )
    Creator = ReadCapStep(Document, Profile)
    Sketch = ReplaceValue(
        Profile,
        entities=tuple(
            ReplaceValue(Entity, attributes=FreezeMapping(), provenance=None)
            for Entity in Profile.entities
        ),
        attributes=FreezeMapping(),
        provenance=None,
    )
    Extrusion = ReplaceValue(
        Creator,
        order=0,
        input_feature_ids=(),
        attributes=FreezeMapping(),
        provenance=None,
    )
    Depth = ReplaceValue(Driver, attributes=FreezeMapping(), provenance=None)
    Design = ColdPartDoc(
        Document,
        NameValue,
        (Depth,),
        (Sketch,),
        (Extrusion,),
        (ReplaceValue(BodyValue, name=Extrusion.name),),
    )
    _ = ProjectCapsule(Design)
    return Design
