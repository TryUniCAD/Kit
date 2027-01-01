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
from tests.Convert.Solidworks.PartConversion.ConicSolids.MakeSolidInput import (
    MakeSolidInput,
)


# an unaccounted stream invalidates reconstruction and a derived solid cannot substitute for raw kernel bytes
@MarkTests.parametrize("Ellipse", (False, True))
def TestSolidGuard(TmpPath: FilePath, Ellipse: bool) -> None:
    Payload, _, _ = MakeSolidInput(Ellipse, 0)
    with ExpectError(SldprtFormatError, match="no readable Parasolid payload"):
        _ = ExtractBrep(Payload, TmpPath, source_format="solidworks.sldprt")
    assert not tuple(TmpPath.iterdir())
    Streams = SldprtArchive.from_bytes(Payload).streams
    Repacked = BuildSldprt(Streams, Template=Payload)
    assert OpenDocument(Repacked, source_format="solidworks.sldprt").brep is not None
    Streams["Contents/Unrepresented"] = b"extra model state"
    Changed = BuildSldprt(Streams, Template=Payload)
    with ExpectError(SldprtFormatError, match="no readable Parasolid payload"):
        _ = OpenDocument(Changed, source_format="solidworks.sldprt")
    Partial = OpenDocument(Changed, source_format="solidworks.sldprt", strict=False)
    assert Partial.brep is None and not Partial.brep_payloads
    assert Partial.metadata["solidworks_source_bytes"] == Changed


# the measured source must regenerate exactly before replacing its geometry with another valid solid becomes a meaningful refusal
@MarkTests.parametrize("Ellipse", (False, True))
def TestStaleSolid(Ellipse: bool) -> None:
    Payload, Epoch, Options = MakeSolidInput(Ellipse, 0)
    Other, _, _ = MakeSolidInput(Ellipse, 1)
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
    Refused = BytesIO()
    with ExpectError(ValueError, match="cold readback differs"):
        _ = WriteDocument(
            Stale,
            Refused,
            destination_format="solidworks.sldprt",
            values=Options.values,
        )
    assert not Refused.getvalue()
