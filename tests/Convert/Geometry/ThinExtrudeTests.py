from dataclasses import replace as ReplaceValue
from math import hypot as Hypot
from typing import cast as CastValue

from pytest import approx as Approx, mark as TestMark

from convert.adapters.solidworks.Core.Partition.PartMass import ReadPartMass
from convert.adapters.solidworks.Core.Thin.ThinGeometry import MakeThinBody
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureBody import DesignBody
from interchange.Features.FeatureStep import FeatureStep
from interchange.Features.Thin.FeatureThinExt import ThinExtrude
from interchange.geometry.Models.GeometryCurves import LineGeometry
from interchange.geometry.Models.Sketch import Sketch, SketchEntity
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordConfig import Configuration
from interchange.Records.RecordParameter import Parameter, ParameterValue
from interchange.Records.RecordSource import CadSource


# independent neutral models must evaluate all wall sides frames and live edits through complete document boundaries
@TestMark.parametrize("WallMode", (0, 1, 2))
@TestMark.parametrize("IsReversed", (False, True))
@TestMark.parametrize("UnitName,Factor", (("mm", 1.0), ("in", 25.4)))
def TestThinShape(
    WallMode: int, IsReversed: bool, UnitName: str, Factor: float
) -> None:
    Definition = ThinExtrude(
        "depth", "first-wall", "second-wall", "profile-line", WallMode, IsReversed
    )
    Params = tuple(
        Parameter(
            Identity,
            Identity,
            ParameterValue(Magnitude / Factor, ValueKind.KLength, UnitName),
            owner_id="thin",
        )
        for Identity, Magnitude in (
            ("depth", 11.7),
            ("first-wall", 2.3),
            ("second-wall", 0.9),
        )
    )
    Frame = Transform(
        SpaceVector(7, -13, 19),
        SpaceVector(0, 1, 0),
        SpaceVector(0, 0, 1),
        SpaceVector(1, 0, 0),
    )
    SketchValue = Sketch(
        "sketch",
        "Diagonal",
        "plane",
        (
            SketchEntity(
                "profile-line",
                "line",
                LineGeometry(PlaneVector(1, -3), PlaneVector(8, 8)),
            ),
        ),
    )
    StepValue = FeatureStep(
        "thin",
        "Wall",
        FeatureKind.KExtrusion,
        0,
        sketch_id=SketchValue.id,
        parameter_ids=tuple(Value.id for Value in Params),
        operation=BooleanOp.KCreate,
        definition=Definition,
        OutputBodyIds=("body",),
    )
    Document = CadDocument(
        CadSource("kit.cad.json", "authored-neutral-thin.json", "0" * 64),
        (Configuration("config", "Default", True),),
        Params,
        (SupportPlane("plane", "Datum", Frame),),
        (SketchValue,),
        (),
        (StepValue,),
        (DesignBody("body", "Wall", "thin"),),
    )
    Document = CadDocument.from_json(Document.to_json())
    Document.assert_valid()
    Geometry, Volume, AreaValue, Bounds = MakeThinBody(
        StepValue,
        Definition,
        {Value.id: Value for Value in Document.parameters},
        {SketchValue.id: SketchValue},
        {Value.id: Value for Value in Document.support_planes},
        "body",
    )
    Moments = ReadPartMass(Geometry, Bounds)
    Length = Hypot(7, 11)
    assert Volume == Approx(Length * 2.3 * 11.7)
    assert AreaValue == Approx(2 * (Length * 2.3 + Length * 11.7 + 2.3 * 11.7))
    assert Moments is not None and Moments.Volume == Approx(Volume)
    assert Moments.Centroid[0] == Approx(7 + (-1 if IsReversed else 1) * 11.7 / 2)
    assert (len(Geometry.faces), len(Geometry.edges), len(Geometry.vertices)) == (
        6,
        12,
        8,
    )
    Edited = ReplaceValue(
        Document,
        parameters=tuple(
            (
                ReplaceValue(
                    Value,
                    value=ParameterValue(
                        CastValue(float, Value.value.value) * 1.4,
                        ValueKind.KLength,
                        UnitName,
                    ),
                )
                if Value.id == "first-wall"
                else Value
            )
            for Value in Document.parameters
        ),
    )
    Edited.assert_valid()
    Changed, ChangedVolume, _, ChangedBounds = MakeThinBody(
        StepValue,
        Definition,
        {Value.id: Value for Value in Edited.parameters},
        {SketchValue.id: SketchValue},
        {Value.id: Value for Value in Edited.support_planes},
        "body",
    )
    assert ChangedVolume == Approx(Volume * 1.4) and ChangedBounds != Bounds
    assert ReadPartMass(Changed, ChangedBounds) is not None
    Retained = ReplaceValue(
        Document,
        parameters=tuple(
            (
                ReplaceValue(
                    Value,
                    value=ParameterValue(33.7 / Factor, ValueKind.KLength, UnitName),
                )
                if Value.id == "second-wall"
                else Value
            )
            for Value in Document.parameters
        ),
    )
    Retained.assert_valid()
    RetainedGeometry, RetainedVolume, _, RetainedBounds = MakeThinBody(
        StepValue,
        Definition,
        {Value.id: Value for Value in Retained.parameters},
        {SketchValue.id: SketchValue},
        {Value.id: Value for Value in Retained.support_planes},
        "body",
    )
    assert (
        RetainedGeometry == Geometry
        and RetainedVolume == Volume
        and RetainedBounds == Bounds
    )
