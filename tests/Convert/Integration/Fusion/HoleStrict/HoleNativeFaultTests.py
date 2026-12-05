from dataclasses import replace as Replace

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.EntityCodec.Model.ValueStruct import ValueStruct
from convert.Formats.Fusion.Holes.ReadHoleSupport import ReadHoleSupport
from tests.Convert.Api.Fusion.HoleIntent.HoleArchive import (
    ChangeHoleFile,
    KHoleCases,
    KHoleRoot,
)


# exact native support point and control contradictions must fail after valid archive framing has been preserved
@Pytest.mark.parametrize("Fault", ("point", "support", "axis", "diameter"))
def CheckHoleNative(Fault: str) -> None:
    Source = KHoleRoot / KHoleCases[0][0]
    Model = ReadDocument(Source.read_bytes())
    Graph = BuildGraph(Model)
    Proof, _, _ = ReadHoleSupport(Model, Graph)
    if Fault == "point":
        PointValue = Proof.Origin.Fields["point3d"]
        assert isinstance(PointValue, ValueStruct)
        Altered = Replace(
            PointValue,
            Fields=tuple(
                (
                    Replace(Value, Value=NumberValue(Value.Value) + 0.125)
                    if Value.FieldName == "x"
                    else Value
                )
                for Value in PointValue.Fields
            ),
        )
        Payload = ChangeHoleFile(Source, ((Proof.Origin.ObjectId, "point3d", Altered),))
    elif Fault == "support":
        Payload = ChangeHoleFile(
            Source,
            ((Proof.PointRef.ObjectId, "rRecipe", Proof.Backend.Fields["rRecipe"]),),
        )
    elif Fault == "axis":
        Payload = ChangeHoleFile(
            Source, ((Proof.AxisValue.ObjectId, "axisTrackType", 0),)
        )
    else:
        Diameter = ResolveField(
            Graph, Proof.Feature, "rHoleDiameter", "DcDoubleParameter"
        )
        Payload = ChangeHoleFile(Source, ((Diameter.ObjectId, "value", 0.8),))
    with Pytest.raises(ValueError):
        _ = OpenDocument(Payload, source_format="fusion.f3d")
