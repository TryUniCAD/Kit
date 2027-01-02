from pytest import mark as TestMark, raises as RaisesError

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Container.Format import KeywordsStream, KPartFormatId
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from tests.Convert.Solidworks.JoinedAxis.HingeWireTests import HingeBytes
from tests.Convert.Solidworks.JoinedAxis.MakeAxisDoc import MakeAxisDoc
from tests.Convert.Solidworks.JoinedBoss.JoinedAtomTests import EmitJoined


# structurally readable contradictions must reach design verification instead of failing archive framing
def BreakHinge(Conflict: str) -> bytes:
    Payload = HingeBytes(MakeAxisDoc("HingeEnvelope"))
    Archive = SldprtArchive.from_bytes(Payload)
    Streams = dict(Archive.streams)
    if Conflict == "keyword":
        Streams[KeywordsStream] = Streams[KeywordsStream].replace(
            b"HingeAxis", b"FalseAxis"
        )
    elif Conflict == "order":
        Streams["Contents/Definition"] = Streams.pop("Contents/Definition")
    else:
        Linked = ReadNativeLink(Archive, 0)
        Hinge = RequireNative(Linked.ResolvedValue.RootsValue[-1], "moRefAxis_c")
        Fields = RequireNative(
            Hinge.FieldsValue["f700"], "moPlaneInterAxisData_c"
        ).FieldsValue
        if Conflict == "planes":
            Fields["f80"], Fields["f88"] = Fields["f88"], Fields["f80"]
        else:
            assert Conflict == "endpoint"
            Fields["f30"] = {"x": 0.0, "y": 0.0, "z": -0.0007}
        Streams[Linked.StreamName] = EmitJoined(Linked)
    assert tuple(Streams.items()) != tuple(Archive.streams.items())
    return BuildSldprt(Streams, FormatVersion=4)


# a contradictory axis invalidates the combined history even when both stock profiles remain intact
@TestMark.parametrize("IncludeBrep", (False, True))
@TestMark.parametrize("Conflict", ("keyword", "planes", "endpoint", "order"))
def TestHingeBreak(Conflict: str, IncludeBrep: bool) -> None:
    Payload = BreakHinge(Conflict)
    with RaisesError(SldprtFormatError, match="Generated joined boss"):
        _ = OpenDocument(Payload, source_format=KPartFormatId, include_brep=IncludeBrep)
    Partial = OpenDocument(
        Payload, source_format=KPartFormatId, include_brep=IncludeBrep, strict=False
    )
    assert "sldprt.joined_unresolved" in {Issue.code for Issue in Partial.diagnostics}
    assert Partial.brep is None and not Partial.brep_payloads
    assert not Partial.bodies and not Partial.parameters and not Partial.sketches
    assert not Partial.selections and not Partial.support_planes
    assert Partial.feature_timeline
    for Owner in Partial.feature_timeline:
        assert Owner.kind == FeatureKind.KNative and Owner.definition is None
        assert not Owner.OutputBodyIds
    assert Partial.validate() == ()
    assert CadDocument.from_json(Partial.to_json()) == Partial
