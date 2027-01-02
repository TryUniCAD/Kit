from dataclasses import replace as ReplaceValue
from io import BytesIO
from pathlib import Path as FilePath

from pytest import raises as ExpectError

from convert import extract_brep as ExtractBrep
from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from tests.Convert.Solidworks.PartConversion.CutSolids.MakeCutInput import MakeCutInput
from tests.Convert.Solidworks.StockCut.MakeCutDoc import KHoleCuts, KMeasuredCuts


# an altered archive must not supply a speculative solid or turn an inferred boundary into raw kernel bytes
def TestCutGuard(TmpPath: FilePath) -> None:
    Payload, _ = MakeCutInput(KMeasuredCuts[0])
    with ExpectError(SldprtFormatError, match="no readable Parasolid payload"):
        _ = ExtractBrep(Payload, TmpPath, source_format="solidworks.sldprt")
    assert not tuple(TmpPath.iterdir())
    Streams = SldprtArchive.from_bytes(Payload).streams
    Repacked = BuildSldprt(Streams, Template=Payload)
    assert OpenDocument(Repacked, source_format="solidworks.sldprt").brep is not None
    for Stream in ("_MO_VERSION_19000/Biography", "Contents/Unrepresented"):
        Changed = BuildSldprt(
            {**Streams, Stream: Streams.get(Stream, b"") + b"extra"}, Template=Payload
        )
        with ExpectError(SldprtFormatError):
            _ = OpenDocument(Changed, source_format="solidworks.sldprt")
        Partial = OpenDocument(Changed, source_format="solidworks.sldprt", strict=False)
        assert Partial.brep is None and not Partial.brep_payloads
        assert Partial.metadata["solidworks_source_bytes"] == Changed
        assert all(Solid.topology.volume is None for Solid in Partial.bodies)


# neither a different pair of solids nor selecting the other body may reuse the measured publication
def TestCutStale() -> None:
    Request = KMeasuredCuts[0]
    Payload, Options = MakeCutInput(Request)
    Other, _ = MakeCutInput(KHoleCuts[0])
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Different = OpenDocument(Other, source_format="solidworks.sldprt")
    assert Document.brep is not None and Different.brep is not None
    assert Document.brep != Different.brep
    Second = Document.bodies[1].final_feature_id
    (Cutter,) = (
        Entry
        for Entry in Document.feature_timeline
        if Entry.id == Document.bodies[0].final_feature_id
    )
    (Choice,) = (
        Entry for Entry in Document.selections if Entry.id in Cutter.selection_ids
    )
    Moved = ReplaceValue(Choice, path=(ReplaceValue(Choice.path[0], entity_id=Second),))
    Picks = tuple(Moved if Entry == Choice else Entry for Entry in Document.selections)
    for Stale, Reason in (
        (ReplaceValue(Document, brep=Different.brep), "cold readback differs"),
        (ReplaceValue(Document, selections=Picks), "selected first stock"),
    ):
        with ExpectError(ValueError, match=Reason):
            _ = PrepareNative(Stale, BytesIO(), Request.WrittenAt, Options)
        Refused = BytesIO(b"untouched")
        with ExpectError(ValueError, match=Reason):
            _ = WriteDocument(
                Stale,
                Refused,
                destination_format="solidworks.sldprt",
                values=Options.values,
            )
        assert Refused.getvalue() == b"untouched" and Refused.tell() == 0
