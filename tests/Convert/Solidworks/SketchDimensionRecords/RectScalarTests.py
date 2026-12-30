# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from pathlib import Path as FilePath
from struct import pack as PackValue, unpack_from as ReadValue

from pytest import mark as TestMark

from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.api.ApiOpen import OpenDocument

# the retained native control fixes the layout independently of the mutated display text
KArchivePath = (
    FilePath(__file__).resolve().parents[4]
    / "re/automation/PairedCaptures/P03/solidworks-db1390476325/P03-solidworks-baseline-a.SLDPRT"
)

# the measured scalar is owned by the resolved sketch record in this exact pinned control
KSourceStream = "Contents/Config-0-ResolvedFeatures"

# the test can contrast corruption of the owner without changing sketch point bytes
KSourceOffset = 7509

# the keyword stream holds only the decimal display text for the same dimension
KKeywordStream = "swXmlContents/KeyWords"


# the replay changes display text and optionally the typed scalar while keeping vendor points intact
def ReadContrast(CorruptScalar: bool) -> bytes:
    SourceBytes = KArchivePath.read_bytes()
    Streams = SldprtArchive.from_bytes(SourceBytes).streams
    Original = b'Name="width_mm">40<'
    assert Streams[KKeywordStream].count(Original) == 1
    Streams[KKeywordStream] = Streams[KKeywordStream].replace(
        Original, b'Name="width_mm">39.99<'
    )
    if CorruptScalar:
        ResolvedBytes = Streams[KSourceStream]
        assert ReadValue("<d", ResolvedBytes, KSourceOffset) == (0.04,)
        Streams[KSourceStream] = (
            ResolvedBytes[:KSourceOffset]
            + PackValue("<d", 0.041)
            + ResolvedBytes[KSourceOffset + 8 :]
        )
    return BuildSldprt(Streams, Template=SourceBytes)


# conflicting display text needs a corroborated scalar from the same sketch
@TestMark.parametrize("CorruptScalar", (False, True))
def CheckRectScalar(CorruptScalar: bool) -> None:
    Model = OpenDocument(
        ReadContrast(CorruptScalar), IncludeBrep=False, IncludeTess=False
    )
    (Width,) = (
        Parameter for Parameter in Model.parameters if Parameter.name == "width_mm"
    )
    assert Width.attributes["source_text"] == "39.99"
    assert Width.value.value == (39.99 if CorruptScalar else 40.0)
    assert Width.provenance is not None
    (ScalarSpan,) = Width.provenance.spans
    if CorruptScalar:
        assert ScalarSpan.record_kind == "feature-record"
    else:
        assert (
            ScalarSpan.stream,
            ScalarSpan.offset,
            ScalarSpan.length,
            ScalarSpan.record_kind,
        ) == (
            KSourceStream,
            KSourceOffset,
            8,
            "dimension-scalar",
        )
        (Sketch,) = (
            EntryValue
            for EntryValue in Model.sketches
            if Width.id in EntryValue.parameter_ids
        )
        (RuleValue,) = (
            EntryValue
            for EntryValue in Sketch.constraints
            if EntryValue.parameter_id == Width.id
        )
        assert RuleValue.provenance is not None
        assert RuleValue.provenance.spans[-1] == ScalarSpan
