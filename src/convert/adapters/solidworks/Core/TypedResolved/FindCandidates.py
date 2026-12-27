# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from convert.adapters.solidworks.Archive.Counts.ReadCount import ReadCount
from convert.adapters.solidworks.Archive.Reading.BinaryReader import BinaryReader
from convert.adapters.solidworks.Archive.Reading.ReadNativeText import ReadTextMut
from convert.adapters.solidworks.Archive.Tags.ReadTag import ReadTag
from convert.adapters.solidworks.Core.Native import NativeModel


# the common concept list can refer to earlier feature roots without reopening their bodies
def ReadAliasesMut(Cursor: BinaryReader) -> tuple[int, ...]:
    Count, Cursor.OffsetValue = ReadCount(
        Cursor.BytesValue, Cursor.OffsetValue, LimitValue=Cursor.LimitValue
    )
    if Count > (Cursor.GetRemaining() - 4) // 2:
        raise ValueError("truncated concept reference list")
    Slots: list[int] = []
    for _ in range(Count):
        TagValue, Cursor.OffsetValue = ReadTag(
            Cursor.BytesValue, Cursor.OffsetValue, LimitValue=Cursor.LimitValue
        )
        if TagValue.KindValue != "ObjectRef" or TagValue.IndexValue is None:
            raise ValueError("concept reference is not an existing object alias")
        Slots.append(TagValue.IndexValue)
    _ = Cursor.TakeBytes(4)
    return tuple(Slots)


# the shared prefix precedes feature specific fields that may lack a typed body reader
def ReadParentSlots(DataValue: bytes, NameEnd: int) -> tuple[int, ...]:
    Cursor = BinaryReader(DataValue, NameEnd)
    _ = Cursor.TakeBytes(16)
    _ = ReadTextMut(Cursor)
    if Cursor.ReadUnsigned(4):
        _ = ReadAliasesMut(Cursor)
    TagValue, Cursor.OffsetValue = ReadTag(DataValue, Cursor.OffsetValue)
    if TagValue.KindValue not in {"Null", "ObjectRef"}:
        return ()
    return ReadAliasesMut(Cursor)


# only unspecialized features need alias recovery from their saved prefixes
def FindCandidates(
    Model: NativeModel,
) -> tuple[dict[int, int], dict[int, tuple[int, tuple[int, ...]]]]:
    SpecializedIds = {Operation.object_id for Operation in Model.operations}
    SpecializedIds.update(Sketch.object_id for Sketch in Model.sketches)
    SpecializedIds.update(Plane.object_id for Plane in Model.planes)
    Names = {NameValue.offset: NameValue for NameValue in Model.names}
    FeatureIds: dict[int, int] = {}
    Candidates: dict[int, tuple[int, tuple[int, ...]]] = {}
    for Feature in Model.features:
        Offset = Feature.native_offset
        NameValue = Names.get(Offset) if Offset is not None else None
        if (
            Offset is None
            or NameValue is None
            or NameValue.object_id != Feature.object_id
        ):
            continue
        FeatureIds[Offset] = Feature.object_id
        if Feature.object_id in SpecializedIds:
            continue
        try:
            Slots = ReadParentSlots(Feature.data, NameValue.text_end - Offset)
        except ValueError:
            continue
        if Slots:
            Candidates[Offset] = (Feature.object_id, Slots)
    return FeatureIds, Candidates
