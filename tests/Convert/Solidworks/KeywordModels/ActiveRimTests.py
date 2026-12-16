# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256 as ShaDigest
from pathlib import Path as FilePath

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from interchange import GeometryKind, SketchEntity


# the reopened part contains a single profile circle supported by a face
def ReadRim(Source: bytes) -> SketchEntity:
    Document = OpenDocument(
        Source, source_format="solidworks.sldprt", strict=True, include_brep=False
    )
    (Profile,) = tuple(
        Entry for Entry in Document.sketches if Entry.name == "RecipeProfile"
    )
    (Circle,) = tuple(
        Entry for Entry in Profile.entities if Entry.kind == GeometryKind.CIRCLE
    )
    return Circle


# changing the explicit construction role must override the matching closed endpoints
def TestCircleRole() -> None:
    Source = (
        FilePath(__file__).resolve().parents[4]
        / "re/solidworks/CatalogueEvidence/FaceProfile/UpToPlane.SLDPRT"
    ).read_bytes()
    assert (
        ShaDigest(Source).hexdigest()
        == "1adf1c8636219b45bf9bed1f7eee29c34f5a0a56c15927bbf71dbbdf744a6c2b"
    )
    Circle = ReadRim(Source)
    assert not Circle.construction
    assert Circle.provenance is not None
    (Marker,) = Circle.provenance.spans
    Streams = SldprtArchive.from_bytes(Source).streams
    Payload = bytearray(Streams[Marker.stream])
    Start = Marker.offset + 27
    assert Payload[Start : Start + 2] == bytes((1, 0))
    Payload[Start] = 2
    Streams[Marker.stream] = bytes(Payload)
    Changed = BuildSldprt(Streams, Template=Source)
    assert ReadRim(Changed).construction
