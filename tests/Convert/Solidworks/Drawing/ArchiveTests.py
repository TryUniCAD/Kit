from hashlib import sha256 as HashBytes

from pytest import mark as TestMark, raises as ExpectError

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import (
    KComponentTreeStream,
    KeywordsStream,
    KitDocStream,
    KResolvedFeaturesStream,
)
from convert.adapters.solidworks.Core.Native import EncodeNativeXml, ParseXml
from convert.adapters.solidworks.Core.ParseDisplay import KInformationStream
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets
from tests.Convert.Solidworks.Drawing.DrawingInputs import ReadDrawing


# repacking both indexes without changing their meaning isolates the effect of damaged records in refusal cases
def TestRepacked() -> None:
    Payload = ReadDrawing("multisheet")
    Streams = SldprtArchive.from_bytes(Payload).streams
    for Stream in (KeywordsStream, KInformationStream):
        Streams[Stream] = EncodeNativeXml(ParseXml(Streams[Stream]))
    Updated = BuildSldprt(Streams, Template=Payload)
    Report = InspectSheets(Updated)
    assert Report.SourceDigest == HashBytes(Updated).hexdigest()
    assert Report.Sheets == InspectSheets(Payload).Sheets


# positive drawing evidence must not authorize containers with a conflicting identity or damaged required metadata
@TestMark.parametrize(
    ("Stream", "Content"),
    (
        (KitDocStream, b"{}"),
        (KComponentTreeStream, b"<swModel/>"),
        (KResolvedFeaturesStream, b"unexpected"),
        ("Contents/Definition", b"invalid root"),
        ("Contents/Definition", None),
        ("_MO_VERSION_19000/History", None),
        ("_MO_VERSION_18000/History", b"conflict"),
        (KeywordsStream, b"<Sheet>"),
        (KeywordsStream, None),
        (KInformationStream, b"<Properties>"),
        (KInformationStream, None),
    ),
)
def TestBadArchive(Stream: str, Content: bytes | None) -> None:
    Payload = ReadDrawing("standard")
    Streams = SldprtArchive.from_bytes(Payload).streams
    if Content is None:
        del Streams[Stream]
    else:
        Streams[Stream] = Content
    Changed = BuildSldprt(Streams, Template=Payload)
    with ExpectError(ValueError):
        _ = InspectSheets(Changed)
