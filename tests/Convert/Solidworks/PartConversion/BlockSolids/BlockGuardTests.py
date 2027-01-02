from dataclasses import replace as ReplaceValue
from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests, raises as ExpectError

from convert import extract_brep as ExtractBrep
from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from tests.Convert.Solidworks.PartConversion.BlockSolids.MakeBlockInput import (
    MakeBlockInput,
)


# a generated boundary cannot supply raw kernel data or survive an unaccounted change outside the feature stream
@MarkTests.parametrize("Bevel", (False, True))
def TestBlockGuard(TmpPath: FilePath, Bevel: bool) -> None:
    Payload, _, _ = MakeBlockInput(Bevel, 1)
    with ExpectError(SldprtFormatError, match="no readable Parasolid payload"):
        _ = ExtractBrep(Payload, TmpPath, source_format="solidworks.sldprt")
    assert not tuple(TmpPath.iterdir())
    Streams = SldprtArchive.from_bytes(Payload).streams
    Repacked = BuildSldprt(Streams, Template=Payload)
    assert OpenDocument(Repacked, source_format="solidworks.sldprt").brep is not None
    for Stream in ("_MO_VERSION_19000/Biography", "Contents/Unrepresented"):
        Altered = {**Streams, Stream: Streams.get(Stream, b"") + b"extra"}
        Changed = BuildSldprt(Altered, Template=Payload)
        with ExpectError(SldprtFormatError, match="no readable Parasolid payload"):
            _ = OpenDocument(Changed, source_format="solidworks.sldprt")
        Partial = OpenDocument(Changed, source_format="solidworks.sldprt", strict=False)
        assert Partial.brep is None and not Partial.brep_payloads
        assert Partial.metadata["solidworks_source_bytes"] == Changed
        assert Partial.bodies[0].topology.volume is None


# measured archives must reproduce exactly before substituting a different solid tests the publication guard
@MarkTests.parametrize("Bevel", (False, True))
@MarkTests.parametrize("Index", (0, 1))
def TestStaleBlock(Bevel: bool, Index: int) -> None:
    Payload, Epoch, Options = MakeBlockInput(Bevel, Index)
    Other, _, Pending = MakeBlockInput(Bevel, Index + 2)
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Different = OpenDocument(Other, source_format="solidworks.sldprt")
    assert Document.brep is not None and Different.brep is not None
    assert Document.brep != Different.brep
    Output = BytesIO()
    Result = WriteDocument(
        Document, Output, destination_format="solidworks.sldprt", values=Options.values
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    assert Output.getvalue() == Payload
    Stale = ReplaceValue(Document, brep=Different.brep)
    with ExpectError(ValueError, match="cold readback differs"):
        _ = PrepareNative(Stale, BytesIO(), Epoch, Options)
    Refused = BytesIO(b"untouched")
    with ExpectError(ValueError, match="cold readback differs"):
        _ = WriteDocument(
            Stale,
            Refused,
            destination_format="solidworks.sldprt",
            values=Options.values,
        )
    assert Refused.getvalue() == b"untouched" and Refused.tell() == 0
    with ExpectError(ValueError, match="no unique exact native measurement"):
        _ = WriteDocument(
            Different,
            Refused,
            destination_format="solidworks.sldprt",
            values=Pending.values,
        )
    assert Refused.getvalue() == b"untouched" and Refused.tell() == 0
