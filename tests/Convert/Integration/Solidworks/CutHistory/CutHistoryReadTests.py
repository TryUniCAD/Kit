from json import loads as LoadJson
from math import fsum as SumFloats

from pytest import approx as Approx, mark as TestMark

from convert import open_document as OpenDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Api.ApiTestPaths import KRootPath

# the independent native capture includes dimension edits and two distinct principal face frames
KCaptureDir = KRootPath / "re/automation/PairedCaptures/P04/solidworks-c1986308375a"


# creating the earlier body must retain the cut face frame direction and independently measured geometry
@TestMark.parametrize(
    "Suffix",
    (
        "baseline-a",
        "baseline-b",
        "edit-cut_depth_mm-5",
        "edit-depth_mm-12",
        "plane-yz",
        "termination-through-all",
    ),
)
def TestCutRead(Suffix: str) -> None:
    Source = KCaptureDir / f"P04-solidworks-{Suffix}.SLDPRT"
    Measured = LoadJson((KCaptureDir / "measurements.json").read_bytes())[
        "observations"
    ]["reopened_files"][Source.name]
    Document = OpenDocument(Source, strict=True, include_brep=True)
    BossStep, CutStep = (
        Feature
        for Feature in Document.feature_timeline
        if Feature.operation is not None
    )
    assert (BossStep.operation, CutStep.operation) == (
        BooleanOp.KCreate,
        BooleanOp.KCutOperation,
    )
    assert isinstance(CutStep.definition, ExtrudeFeature)
    assert CutStep.definition.direction is not None and CutStep.definition.reversed
    Sketch = next(Value for Value in Document.sketches if Value.id == CutStep.sketch_id)
    Frame = next(
        Value.transform
        for Value in Document.support_planes
        if Value.id == Sketch.support_plane_id
    )
    Native = next(
        Value for Value in Measured["sketches"] if Value["name"] == Sketch.name
    )["model_to_sketch_transform"]
    Expected = (
        tuple(
            -1000
            * SumFloats(
                Native[9 + Member] * Native[3 * Index + Member] for Member in range(3)
            )
            for Index in range(3)
        ),
        tuple(Native[3 * Index] for Index in range(3)),
        tuple(Native[3 * Index + 1] for Index in range(3)),
        tuple(Native[3 * Index + 2] for Index in range(3)),
    )
    for Actual, Values in zip(
        (Frame.origin, Frame.x_axis, Frame.y_axis, Frame.z_axis), Expected, strict=True
    ):
        assert (Actual.x, Actual.y, Actual.z) == Approx(Values)
    Direction = CutStep.definition.direction
    assert (-Direction.x, -Direction.y, -Direction.z) == Approx(
        tuple(-Value for Value in Expected[3])
    )
    (BodyValue,) = Document.bodies
    assert BodyValue.final_feature_id == CutStep.id and Document.brep is not None
    assert BodyValue.topology.volume == Approx(Measured["volume_mm3"])
    assert BodyValue.attributes["solidworks.body_centroid_mm"] == Approx(
        Measured["center_of_mass_mm"]
    )
