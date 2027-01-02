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
from convert.adapters.solidworks.Container.Format import KGhostPartition
from convert.adapters.solidworks.Container.Parasolid import DecodePartition
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from tests.Convert.Solidworks.PartConversion.SweepSolid.MakeSweepInput import (
    MakeSweepInput,
)
from tests.Convert.Solidworks.SweepWriting.MakeSweepDoc import KSweepCases


# raw extraction must keep the actual support packets separate from the derived swept solid
def TestSweepRaw(TmpPath: FilePath) -> None:
    Payload, _ = MakeSweepInput(0)
    Streams = SldprtArchive.from_bytes(Payload).streams
    Expected = {
        Packet.data
        for Stream in (KGhostPartition, "Contents/Config-0-ResolvedFeatures")
        for Packet in DecodePartition(Streams[Stream], Stream)
    }
    Paths = ExtractBrep(Payload, TmpPath, source_format="solidworks.sldprt")
    assert len(Paths) == len(Expected) == 2
    assert {Entry.read_bytes() for Entry in Paths} == Expected


# matching the wire shape alone could admit a different encoding or hide an unrelated partition
def TestSweepGuard() -> None:
    Payload, _ = MakeSweepInput(0)
    WideBar, _ = MakeSweepInput(1)
    Quick, _ = MakeSweepInput(0, True)
    Streams = SldprtArchive.from_bytes(Payload).streams
    Other = SldprtArchive.from_bytes(WideBar).streams[KGhostPartition]
    Alternate = SldprtArchive.from_bytes(Quick).streams[KGhostPartition]
    Original = Streams[KGhostPartition]
    assert Original != Other and Original != Alternate
    assert DecodePartition(Original)[0].data == DecodePartition(Alternate)[0].data
    Repacked = BuildSldprt(Streams, Template=Payload)
    assert OpenDocument(Repacked, source_format="solidworks.sldprt").brep is not None
    for Stream, DataValue in (
        (KGhostPartition, Other),
        (KGhostPartition, Alternate),
        ("Contents/Unrepresented", b"extra model state"),
    ):
        Changed = BuildSldprt({**Streams, Stream: DataValue}, Template=Payload)
        with ExpectError(
            SldprtFormatError, match="Generated sweep has no proven solid"
        ):
            _ = OpenDocument(Changed, source_format="solidworks.sldprt")
        Partial = OpenDocument(Changed, source_format="solidworks.sldprt", strict=False)
        assert (
            Partial.brep is None
            and Partial.metadata["solidworks_source_bytes"] == Changed
        )
        assert all(Solid.topology.volume is None for Solid in Partial.bodies)
    Extra = BuildSldprt(
        {**Streams, "Contents/Config-1-GhostPartition": Other}, Template=Payload
    )
    assert (
        OpenDocument(Extra, source_format="solidworks.sldprt", strict=False).brep
        is None
    )


# stale geometry and forged mass must each invalidate an otherwise measured archive before publication
def TestStaleSweep() -> None:
    Payload, Options = MakeSweepInput(0)
    Other, _ = MakeSweepInput(1)
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Different = OpenDocument(Other, source_format="solidworks.sldprt")
    assert Document.brep is not None and Different.brep is not None
    assert Document.brep != Different.brep
    (Solid,) = Document.bodies
    Altered = ReplaceValue(
        Solid, attributes={**Solid.attributes, "solidworks.body_mass_kg": 0.0}
    )
    for Stale in (
        ReplaceValue(Document, brep=Different.brep),
        ReplaceValue(Document, bodies=(Altered,)),
    ):
        with ExpectError(ValueError, match="cold readback differs"):
            _ = PrepareNative(Stale, BytesIO(), KSweepCases[0].WrittenAt, Options)
        Refused = BytesIO(b"untouched")
        with ExpectError(ValueError, match="cold readback differs"):
            _ = WriteDocument(
                Stale,
                Refused,
                destination_format="solidworks.sldprt",
                values=Options.values,
            )
        assert Refused.getvalue() == b"untouched" and Refused.tell() == 0
