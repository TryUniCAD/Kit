from dataclasses import replace as ReplaceValue
from io import BytesIO
from pathlib import Path as FilePath

from pytest import raises as ExpectError

from convert import extract_brep as ExtractBrep, open_document as OpenDocument
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Solidworks.OpenShells.MakeShellDoc import KShellCases, MakeShellDoc
from tests.Convert.Solidworks.PartConversion.ShellSolid.MakeShellInput import (
    MakeShellInput,
)


# a reversed extrusion must never silently open the opposite end of the stock
def TestReverseBoss() -> None:
    Request = KShellCases[0]
    Document = MakeShellDoc(Request)
    Stock, Shell = Document.feature_timeline
    assert isinstance(Stock.definition, ExtrudeFeature)
    Reversed = ReplaceValue(
        Stock, definition=ReplaceValue(Stock.definition, reversed=True)
    )
    Changed = ReplaceValue(Document, feature_timeline=(Reversed, Shell))
    with ExpectError(ValueError, match="forward"):
        _ = PrepareNative(Changed, BytesIO(), Request.WrittenAt)


# typed regeneration must account for the original cap selection and the entire derived solid
def TestShellStale() -> None:
    Request = KShellCases[1]
    Payload, Options = MakeShellInput(Request)
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Other, _ = MakeShellInput(KShellCases[2])
    Different = OpenDocument(Other, source_format="solidworks.sldprt")
    assert Different.brep is not None and Different.brep != Document.brep
    Stale = ReplaceValue(Document, brep=Different.brep)
    with ExpectError(ValueError, match="cold readback differs"):
        _ = PrepareNative(Stale, BytesIO(), Request.WrittenAt, Options)
    (Choice,) = (
        PickValue
        for PickValue in Document.selections
        if PickValue.path and PickValue.path[0].subelement == "face:1"
    )
    Moved = ReplaceValue(
        Choice, path=(ReplaceValue(Choice.path[0], subelement="face:0"),)
    )
    Picks = tuple(Moved if Entry == Choice else Entry for Entry in Document.selections)
    with ExpectError(ValueError, match="upper stock cap"):
        _ = PrepareNative(
            ReplaceValue(Document, selections=Picks),
            BytesIO(),
            Request.WrittenAt,
            Options,
        )


# derived geometry must never mask an unexpected stream or stand in for a missing raw partition
def TestShellGuard(TmpPath: FilePath) -> None:
    Payload, _ = MakeShellInput(KShellCases[-1])
    with ExpectError(SldprtFormatError, match="no readable Parasolid payload"):
        _ = ExtractBrep(Payload, TmpPath, source_format="solidworks.sldprt")
    assert not tuple(TmpPath.iterdir())
    Streams = SldprtArchive.from_bytes(Payload).streams
    for Stream in ("_MO_VERSION_19000/Biography", "Contents/Config-0-GhostPartition"):
        Changed = BuildSldprt(
            {**Streams, Stream: Streams.get(Stream, b"") + b"extra"}, Template=Payload
        )
        with ExpectError(SldprtFormatError):
            _ = OpenDocument(Changed, source_format="solidworks.sldprt")
        Partial = OpenDocument(Changed, source_format="solidworks.sldprt", strict=False)
        assert Partial.brep is None and not Partial.brep_payloads
        assert Partial.bodies[0].topology.volume is None
        assert Partial.metadata["solidworks_source_bytes"] == Changed
