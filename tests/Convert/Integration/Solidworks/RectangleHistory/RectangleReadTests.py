from collections import Counter
from json import loads as LoadJson

from pytest import approx as Approx, mark as TestMark

from convert import open_document as OpenDocument
from tests.Convert.Api.ApiTestPaths import KRootPath
from tests.Convert.Integration.Solidworks.RectangleHistory.AssertOrigin import (
    AssertOrigin,
)

# these unchanged native saves include repeated state units edits and a different principal support
KCaptureDir = KRootPath / "re/automation/PairedCaptures/P01/solidworks-75b9308cf13e"


# a complete standalone sketch keeps every source rule and live dimension while exposing no phantom solid
@TestMark.parametrize(
    "Suffix",
    (
        "baseline-a",
        "baseline-b",
        "edit-width_mm-41",
        "edit-height_mm-23",
        "units-inch",
        "plane-yz",
    ),
)
@TestMark.parametrize("IncludeBrep", (False, True))
def TestRectRead(Suffix: str, IncludeBrep: bool) -> None:
    Source = KCaptureDir / f"P01-solidworks-{Suffix}.SLDPRT"
    Payload = (KCaptureDir / "measurements.json").read_bytes()
    Measured = LoadJson(Payload)["observations"]["reopened_files"][Source.name]
    Document = OpenDocument(
        Source, strict=True, include_brep=IncludeBrep, include_tessellation=False
    )
    (Sketch,) = Document.sketches
    assert not Document.bodies and Document.brep is None and not Sketch.suppressed
    assert Measured["body_count"] == 0
    assert len(Sketch.closed_profile_entity_ids[0]) == 4
    (Native,) = Measured["sketches"]
    AssertOrigin(Document, Source, Payload, Native["support_name"])
    Rules = tuple(
        Value
        for Value in Sketch.constraints
        if Value.attributes.get("inferred") is not True
    )
    assert len(Rules) == len(Native["relations"]) == 7
    assert Counter(Value.attributes["native_code"] for Value in Rules) == Counter(
        Value["type"] for Value in Native["relations"]
    )
    assert all(Value.provenance is not None and not Value.suppressed for Value in Rules)
    Parameters = {Value.id: Value for Value in Document.parameters}
    for RuleValue in Rules:
        if RuleValue.parameter_id is None:
            continue
        Parameter = Parameters[RuleValue.parameter_id]
        (Expected,) = (
            Value
            for Feature in Measured["feature_tree"]
            if Feature["name"] == Sketch.name
            for Value in Feature["dimensions"]
            if Value["name"] == Parameter.name
        )
        assert Parameter.attributes["native_value"] == Expected["system_value"]
        assert Parameter.value.value == Approx(Expected["system_value"] * 1000)
        assert (
            Parameter.owner_id
            == f"sldprt:feature:{Sketch.attributes['native_object_id']}"
        )
        assert (
            Parameter.role.value == "driving" and Parameter.id in Sketch.parameter_ids
        )
    assert Document.metadata["solidworks_source_bytes"] == Source.read_bytes()
    assert not any(
        Value.code == "sldprt.rectangle_partition_unqualified"
        for Value in Document.diagnostics
    )
