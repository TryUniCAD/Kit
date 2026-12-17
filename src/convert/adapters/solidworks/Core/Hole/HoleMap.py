# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from functools import partial as PartialValue

from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Maps.MapSnapshot import MapSnapshot
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader
from convert.adapters.solidworks.Container.ArchiveCursor import ArchiveCursor
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink


# the unsupported hole suffix must not certify a complete resolved graph
class HoleSeen(BodyUnsupported):
    Snapshot: MapSnapshot

    # the captured prefix is usable only at the expected native owner
    def __init__(self, Snapshot: MapSnapshot) -> None:
        super().__init__("reached the selected native sketch hole")
        self.Snapshot = Snapshot


# archive offsets distinguish the selected feature from other hole objects
def SelectHole(OwnerAt: int, ReaderValue: GraphReader, NodeValue: ArchiveNode) -> None:
    ClassValue = NodeValue.ClassValue
    if (
        isinstance(ClassValue, RuntimeClass)
        and ClassValue.NameValue == "moSketchHole"
        and ClassValue.SchemaValue == 1
        and ReaderValue.Cursor.GetOffset() == OwnerAt
    ):
        raise HoleSeen(ReaderValue.MapValue.Snapshot())


# local hole parameters refer to classes allocated by the inherited archive prefix
def HoleMap(Archive: SldprtArchive, OwnerAt: int) -> MapSnapshot:
    try:
        _ = ReadNativeLink(
            Archive, 0, ReadSource=True, ObserveBody=PartialValue(SelectHole, OwnerAt)
        )
    except HoleSeen as Match:
        return Match.Snapshot
    raise ValueError("the typed archive did not reach the selected hole")


# each isolated field read must preserve independent map allocations and aliases
def HoleCursor(Resolved: bytes, Offset: int, MapValue: MapSnapshot) -> ArchiveCursor:
    Classes = {
        Entry.IndexValue: Entry.EntryValue.NameValue
        for Entry in MapValue.EntriesValue
        if isinstance(Entry.EntryValue, RuntimeClass)
        and Entry.EntryValue.SchemaValue == 1
    }
    return ArchiveCursor(Resolved, Offset, MapValue.CounterValue, Classes, {})
