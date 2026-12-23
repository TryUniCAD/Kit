from hashlib import sha256 as HashBytes
from pathlib import Path as FilePath
from struct import pack_into as PackInto

from pytest import mark as MarkTests

from convert.Formats.Fusion.DesignZip import ReadDesignZip
from convert.Formats.Fusion.DocumentRead import ReadFusionDoc
from tests.Convert.Formats.FusionProof.FusionNumberTests import WithBulk


# contradictory archived primitive state must not retain a qualified seed sketch through public decoding
@MarkTests.parametrize("MutationKind", ("constraint_flag", "line_cache"))
def TestSeedRefusal(MutationKind: str) -> None:
    Source = (
        FilePath(__file__).resolve().parents[5]
        / "re/CadCampaign20261204/FusionNative/Inputs/HoleBaseline.f3d"
    )
    assert HashBytes(Source.read_bytes()).hexdigest() == (
        "d091f4ef8ba41ab4627997944644107745c3f41f74dddb1e369a4b45983e9b34"
    )
    Original = ReadFusionDoc(Source)
    SketchValue = next(
        Value for Value in Original.sketches if Value.name == "SeedProfile"
    )
    Target = next(
        Value
        for Value in SketchValue.entities
        if (
            Value.attributes.get("fusion.point_is_origin") is True
            if MutationKind == "constraint_flag"
            else "fusion.line_native_point_ids" in Value.attributes
        )
    )
    assert Target.provenance is not None
    BulkData, Spans = ReadDesignZip(Source.read_bytes())
    SpanValue = next(
        Value
        for Value in Spans
        if Value.IsPrimary and str(Value.ObjectId) == Target.provenance.native_id
    )
    Modified = bytearray(BulkData)
    if MutationKind == "constraint_flag":
        Modified[SpanValue.EndOffset - 99 + 15] = 2
    else:
        PackInto("<d", Modified, SpanValue.EndOffset - 171, 1.0)
    Readback = ReadFusionDoc(WithBulk(Source, bytes(Modified)))
    SketchValue = next(
        Value for Value in Readback.sketches if Value.name == "SeedProfile"
    )
    assert SketchValue.attributes["fusion.geometry_partial"] is True
    assert any(
        Value.code == "fusion.sketch.primitive" for Value in Readback.diagnostics
    )
