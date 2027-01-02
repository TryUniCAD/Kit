from io import BytesIO

from pytest import mark as MarkTests, raises as ExpectError

from convert import open_document as OpenDocument
from convert.adapters.base.ReadOptions import ReadOptions
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicMode,
    KQuickMode,
)
from convert.adapters.solidworks.Container.Container import (
    BuildSldprt,
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Container.Format import (
    KeywordsStream,
    KResolvedFeaturesStream,
)
from convert.adapters.solidworks.Core.Adapter import SldprtAdapter
from convert.adapters.solidworks.Core.Preparation.Pockets.PreparePocket import (
    PreparePocket,
)
from tests.Convert.Solidworks.PocketWriting.MakePocketDoc import (
    KPocketCases,
    MakePocketDoc,
)


# the compressor must remain identical to the clean control so only the altered streams can cause rejection
def RepackPocket(Streams: dict[str, bytes], Quick: bool) -> bytes:
    Classic = KClassicMode.set(not Quick)
    Previous = KQuickMode.set(Quick)
    try:
        return BuildSldprt(Streams, FormatVersion=4)
    finally:
        KQuickMode.reset(Previous)
        KClassicMode.reset(Classic)


# independent writes supply structurally valid conflicting timestamps and depth labels without corrupting the archive framing
def DamagePocket(Change: str, Quick: bool) -> bytes:
    Label = "SdkPocketWideBeta"
    Source = MakePocketDoc(Label)
    Epoch = 1794700000
    Locator = "C:\\Kit\\Pockets\\" + Label + ".SLDPRT"
    Encoder = "solidworks_quick_deflate" if Quick else "solidworks_classic_deflate"
    Options = WriteOptions(values={"final_destination": Locator, Encoder: True})
    Payload = PreparePocket(Source, BytesIO(), Epoch, Options).BytesValue
    Streams = SldprtArchive.from_bytes(Payload).streams
    assert RepackPocket(Streams, Quick) == Payload
    assert OpenDocument(Payload, source_format="solidworks.sldprt").brep is not None
    if Change == "depth":
        Deeper = MakePocketDoc(Label, KPocketCases[Label].EditedDepth)
        Edited = PreparePocket(Deeper, BytesIO(), Epoch, Options)
        Streams[KeywordsStream] = Edited.StreamsValue[KeywordsStream]
    elif Change == "history":
        Later = PreparePocket(Source, BytesIO(), Epoch + 3600, Options)
        History = "_MO_VERSION_19000/History"
        Streams[History] = Later.StreamsValue[History]
    elif Change == "extra":
        Streams["Contents/Additional"] = b"unclaimed"
    else:
        Streams[KResolvedFeaturesStream] = Streams.pop(KResolvedFeaturesStream)
    Changed = RepackPocket(Streams, Quick)
    assert Changed != Payload and SldprtArchive.from_bytes(Changed).streams == Streams
    return Changed


# even a readable archive must fail strict admission when the complete generated stream proof no longer agrees
@MarkTests.parametrize("Change", ("depth", "history", "extra", "order"))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
def TestPocketProof(Change: str, Quick: bool) -> None:
    Changed = DamagePocket(Change, Quick)
    DesignOnly = ReadOptions(include_brep=False, extract_raw_brep=True)
    with ExpectError(SldprtFormatError):
        _ = SldprtAdapter().read(Changed, DesignOnly)
    for Geometry in (False, True):
        with ExpectError(SldprtFormatError):
            _ = OpenDocument(
                Changed,
                source_format="solidworks.sldprt",
                strict=True,
                include_brep=Geometry,
            )

        if Change == "order":
            Partial = OpenDocument(
                Changed,
                source_format="solidworks.sldprt",
                strict=False,
                include_brep=Geometry,
            )
            assert Partial.brep is None
            assert not any(
                "typed_archive_owner" in Driver.attributes
                for Driver in Partial.parameters
            )
