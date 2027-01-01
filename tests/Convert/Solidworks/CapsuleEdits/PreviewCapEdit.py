from dataclasses import replace as ReplaceValue

from convert.Commands.Qualified.Capsules.CapInput import (
    KCapDepth,
    KCapPoints,
    KCapUnits,
)
from convert.Commands.Qualified.ProjectPartJson import KPartSizes
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from tests.Convert.Solidworks.CapsuleReading.AssertCapBody import AssertCapBody
from tests.Convert.Solidworks.CapsuleReading.AssertCapRing import AssertCapRing
from tests.Convert.Solidworks.PartConversion.Preview.ReadPreview import ReadPreview


# every preview needs the original metre evidence and unchanged sketch but must use the current millimetre depth
def PreviewCapEdit(
    Original: CadDocument,
    Edited: CadDocument,
    Support: str,
    UnitsValue: UnitSystem,
    Depth: float,
) -> None:
    (Initial,) = Original.parameters
    (Driver,) = Edited.parameters
    (Profile,) = Edited.sketches
    (Creator,) = Edited.feature_timeline
    (Carrier,) = Edited.support_planes
    Sketch = Original.sketches[0]
    assert Edited.units == UnitSystem.KMillimeter
    assert Edited.metadata[KCapPoints] == Sketch.attributes[KCapPoints]
    assert Edited.metadata[KCapDepth] == Initial.attributes["native_value"]
    assert Edited.metadata[KCapUnits] == UnitsValue.value
    assert Edited.metadata[KPartSizes] == {Initial.id: Initial.value.value}
    assert Carrier.id == Profile.support_plane_id == Sketch.support_plane_id
    assert Carrier.name == Support + " Plane"
    assert Creator.sketch_id == Profile.id == Sketch.id
    AssertCapRing(Profile, Sketch, 1.0)
    assert Driver.id == Initial.id and Creator.parameter_ids == (Driver.id,)
    assert Creator.id == Driver.owner_id == Edited.bodies[0].final_feature_id
    assert Driver.value.unit == "mm" and Driver.value.value == Depth
    Definition = Creator.definition
    assert isinstance(Definition, ExtrudeFeature) and not Definition.reversed
    assert (
        Definition.end_condition == ExtrudeEnd.KBlind
        and Definition.length == Driver.value
    )
    Preview = ReadPreview(Edited)
    Solid = ReplaceValue(Edited, brep=Preview.Model, bodies=Preview.Bodies)
    AssertCapBody(Solid, Support, Depth)
