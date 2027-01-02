# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from importlib import import_module as ImportModule
from sys import modules as Modules

from pytest import MonkeyPatch

from convert import open_document as OpenDocument
from convert.Formats.Fusion.ArchiveRead.PrimarySpans import PrimarySpans
from convert.Formats.Fusion.ArchiveRead.RecordIndex import RecordIndex
from convert.Formats.Fusion.RecordSpan import RecordSpan
from tests.Convert.Formats.FusionHistoryTests import HistoryArchive


# observing ownership at consumer boundaries proves public reads actually reuse the context
def BindOwnerSpy(
    MonkeyPatch: MonkeyPatch, Requests: list[dict[int, RecordSpan]]
) -> None:

    # consumer requests must resolve to the same ownership map within each read
    def ReadOwners(Spans: tuple[RecordSpan, ...]) -> dict[int, RecordSpan]:
        Owners = PrimarySpans(Spans)
        Requests.append(Owners)
        return Owners

    for ModuleName, ModuleValue in tuple(Modules.items()):
        if (
            ModuleName.startswith("convert.Formats.Fusion.")
            and getattr(ModuleValue, "PrimarySpans", None) is PrimarySpans
        ):
            MonkeyPatch.setattr(ModuleValue, "PrimarySpans", ReadOwners)


# public reads must share one index while preserving the complete legacy projection
def CheckSdkIndex(MonkeyPatch: MonkeyPatch) -> None:
    Reader = ImportModule("convert.Formats.Fusion.DocumentRead")
    Calls: list[RecordIndex] = []
    Requests: list[dict[int, RecordSpan]] = []

    BindOwnerSpy(MonkeyPatch, Requests)

    # capture document contexts to verify isolation across successive public reads
    def BuildIndex(Spans: tuple[RecordSpan, ...]) -> RecordIndex:
        Indexed = RecordIndex(Spans)
        Calls.append(Indexed)
        return Indexed

    MonkeyPatch.setattr(Reader, "RecordIndex", BuildIndex)
    Archive = HistoryArchive()
    Indexed = OpenDocument(Archive, source_format="f3d", strict=False)
    assert len(Requests) >= 7
    assert all(Owners is Calls[0].Primary for Owners in Requests)
    Requests.clear()
    Again = OpenDocument(Archive, source_format="f3d", strict=False)
    assert len(Calls) == 2
    assert Calls[0] is not Calls[1]
    assert Calls[0].Primary is not Calls[1].Primary
    assert Indexed == Again

    # the tuple path provides a reference without sharing ownership dictionaries
    def PlainSpans(Spans: tuple[RecordSpan, ...]) -> tuple[RecordSpan, ...]:
        return Spans

    MonkeyPatch.setattr(Reader, "RecordIndex", PlainSpans)
    Legacy = OpenDocument(Archive, source_format="f3d", strict=False)
    assert Indexed == Legacy
    assert Indexed.to_json() == Legacy.to_json()
