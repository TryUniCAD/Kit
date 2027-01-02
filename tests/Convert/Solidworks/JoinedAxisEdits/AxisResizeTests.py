from dataclasses import replace as ReplaceValue

from pytest import approx as NearValue, mark as TestMark

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.api.EditJoinedPart import (
    EditJoinedPart,
    PreviewJoined,
    ProjectJoined,
    RestoreJoined,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeaturePlaneAxis import PlaneAxis
from interchange.geometry.Models.VectorSpace import SpaceVector
from tests.Convert.Solidworks.JoinedAxis.HingeWireTests import HingeBytes
from tests.Convert.Solidworks.JoinedAxis.MakeAxisDoc import (
    KAxisPlate,
    KAxisSeed,
    MakeAxisDoc,
)
from tests.Convert.Solidworks.JoinedAxisRead.CheckHinge import CheckHinge
from tests.Convert.Solidworks.JoinedSolids.JoinedView import AssertProfile, AssertShell


# the reference must keep its two native owners while only the raised blind end determines the clip
def AssertAxisEdit(
    Source: CadDocument, Edited: CadDocument, PlateDepth: float, RaisedDepth: float
) -> None:
    assert Edited.validate() == () and Edited.units is UnitSystem.KMillimeter
    assert Edited.support_planes == Source.support_planes
    assert Edited.selections == Source.selections
    assert Edited.source.sha256 == Source.source.sha256
    assert not Edited.brep_payloads and '"$bytes"' not in Edited.to_json()
    Plate, Raised, Hinge = Edited.feature_timeline
    (Result,) = Edited.bodies
    assert Result.id == Source.bodies[0].id and Result.final_feature_id == Raised.id
    for Owner, Prior, Driver, Original, Profile, Depth in zip(
        (Plate, Raised),
        Source.feature_timeline[:2],
        Edited.parameters,
        Source.parameters,
        Edited.sketches,
        (PlateDepth, RaisedDepth),
        strict=True,
    ):
        assert Driver.id == Original.id and Driver.owner_id == Owner.id
        assert (Driver.value.value, Driver.value.unit) == (Depth, "m")
        assert Owner == ReplaceValue(Prior, definition=ExtrudeFeature(Driver.value))
        assert Owner.sketch_id == Profile.id
    Upper, Right = Edited.selections
    Center = RaisedDepth * 0.5
    Margin = Center + RaisedDepth * 0.05
    Segment = PlaneAxis(
        Upper.id,
        Right.id,
        SpaceVector(0.0, 0.0, (Center + Margin) / 0.001),
        SpaceVector(0.0, 0.0, (Center - Margin) / 0.001),
    )
    assert Hinge == ReplaceValue(Source.feature_timeline[-1], definition=Segment)


# a precise native plate depth must survive an independent raised edit and return unchanged after both edits
@TestMark.parametrize("IncludeBrep", (False, True))
def TestAxisSteps(IncludeBrep: bool) -> None:
    Model = MakeAxisDoc("HingeEnvelope", Metres=True)
    First, Second = Model.parameters
    Plate, Raised, Hinge = Model.feature_timeline
    Length = ReplaceValue(First.value, value=0.00637, unit="m")
    Authored = ReplaceValue(
        Model,
        parameters=(ReplaceValue(First, value=Length), Second),
        feature_timeline=(
            ReplaceValue(Plate, definition=ExtrudeFeature(Length)),
            Raised,
            Hinge,
        ),
    )
    Payload = HingeBytes(Authored)
    Source = OpenDocument(
        Payload, source_format=KPartFormatId, include_brep=IncludeBrep
    )
    CheckHinge(Source, Authored, Payload)
    Baseline = ProjectJoined(CadDocument.from_json(Source.to_json()))
    Lower, Upper = Baseline.parameters
    assert Lower.value.value == 0.00637
    assert Lower.value.value != 6.37 * 0.001
    Taller = EditJoinedPart(Source, {Upper.id: 20.375})
    AssertAxisEdit(Source, Taller, 0.00637, 20.375 * 0.001)
    Changed = EditJoinedPart(CadDocument.from_json(Taller.to_json()), {Lower.id: 16.0})
    assert Changed.sketches == Baseline.sketches
    assert Changed.feature_timeline[1:] == Taller.feature_timeline[1:]
    AssertAxisEdit(Source, Changed, 0.016, 20.375 * 0.001)
    Restored = RestoreJoined(CadDocument.from_json(Changed.to_json()))
    assert Restored.to_json() == Baseline.to_json()
    Preview = PreviewJoined(Restored)
    assert Preview.brep is not None
    if IncludeBrep:
        assert Preview.brep == Source.brep and Preview.bodies == Source.bodies


# the ledge and upper roof replace equal areas and only the exposed height adds volume
def AssertAxisSolid(Preview: CadDocument) -> None:
    assert Preview.brep is not None
    (Result,) = Preview.bodies
    AssertShell(Preview.brep, Result)
    BaseVolume = 160 * 72 * 20
    RiseVolume = 20 * 10 * 8
    Volume = BaseVolume + RiseVolume
    Center = tuple(
        (Lower * BaseVolume + Upper * RiseVolume) / Volume
        for Lower, Upper in zip((80, 36, 10), (138, 14, 24), strict=True)
    )
    assert Result.attributes["solidworks.body_centroid_mm"] == NearValue(
        Center, rel=1e-12
    )
    assert Result.topology.volume == NearValue(Volume, rel=1e-12)
    AreaValue = 2 * (160 * 72 + 232 * 20 + 30 * 8)
    assert Result.topology.surface_area == NearValue(AreaValue, rel=1e-12)
    Bounds = Result.topology.bounding_box
    assert Bounds is not None
    assert Bounds.minimum == SpaceVector(0.0, 0.0, 0.0)
    Upper = Bounds.maximum
    assert (Upper.x, Upper.y, Upper.z) == NearValue((160.0, 72.0, 28.0), rel=1e-12)


# both the new plate height and the raised footprint exceed the old solid and require one coherent edit
@TestMark.parametrize("IncludeBrep", (False, True))
def TestAxisGrowth(IncludeBrep: bool) -> None:
    Payload = HingeBytes(MakeAxisDoc("HingeEnvelope"))
    Source = OpenDocument(
        Payload, source_format=KPartFormatId, include_brep=IncludeBrep
    )
    Baseline = ProjectJoined(Source)
    First, Second = Baseline.parameters
    Plate, Raised = Baseline.sketches
    Outer = (0.0, 0.0, 160.0, 72.0)
    Inner = (128.0, 9.0, 148.0, 19.0)
    Edited = EditJoinedPart(
        Baseline,
        {First.id: 20.0, Second.id: 28.0},
        Bounds={Plate.id: Outer, Raised.id: Inner},
    )
    Reloaded = CadDocument.from_json(Edited.to_json())
    assert Reloaded.brep is None and Reloaded.metadata == Baseline.metadata
    AssertAxisEdit(Source, Reloaded, 0.020, 0.028)
    AssertProfile(Reloaded.sketches[0], (Outer[0], Outer[1], Outer[2], Outer[3], 20.0))
    AssertProfile(Reloaded.sketches[1], (Inner[0], Inner[1], Inner[2], Inner[3], 28.0))
    Preview = CadDocument.from_json(PreviewJoined(Reloaded).to_json())
    AssertAxisEdit(Source, Preview, 0.020, 0.028)
    AssertAxisSolid(Preview)
    assert RestoreJoined(Reloaded).to_json() == Baseline.to_json()
    Inverse = EditJoinedPart(
        Reloaded,
        {First.id: KAxisPlate[4], Second.id: KAxisSeed[4]},
        Bounds={Plate.id: KAxisPlate[:4], Raised.id: KAxisSeed[:4]},
    )
    assert Inverse.to_json() == Baseline.to_json()
