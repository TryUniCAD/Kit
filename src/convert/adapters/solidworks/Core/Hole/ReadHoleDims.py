# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from math import dist as Distance, isclose as IsClose

from convert.adapters.solidworks.Archive.Maps.MapSnapshot import MapSnapshot
from convert.adapters.solidworks.Container.Archive import (
    KClassRefKind,
    KDefinitionKind,
    ReadTag,
)
from convert.adapters.solidworks.Core.Hole.HoleMap import HoleCursor
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar
from convert.adapters.solidworks.Resolved.BossDepth import ReadDepthRefMut
from convert.adapters.solidworks.Sketch.Cursor import ReadDimFields, SketchArchive


# radial dimensions must carry their own typed parameter and one active circular operand
def CircleScalar(
    Resolved: bytes, Start: int, MapValue: MapSnapshot, Scalar: NativeScalar
) -> None:
    Cursor = SketchArchive(HoleCursor(Resolved, Start, MapValue))
    _ = Cursor.TakePointer(("sgCircleDim",), KDefinitionKind, CompactOnly=True)
    DimId, Parameter, State = ReadDimFields(Cursor, "moLengthParameter_c")
    TypeValue = Cursor.ReadInts("<i4H")
    if (
        TypeValue != (15, 2, 0, 0, 0)
        or State != 0
        or DimId != Scalar.object_id
        or Cursor.Scalars.get(Parameter) != (Scalar.name, Scalar.value)
        or Cursor.ScalarOffsets.get(Parameter) != Scalar.value_offset
        or Scalar.role != "driving"
        or len(Scalar.operands) != 1
        or Scalar.operands[0].entity_index != 0
        or Scalar.operands[0].offset != Cursor.Offset
        or ReadTag(Resolved, Cursor.Offset).kind != KClassRefKind
        or Cursor.ReadInts("<2H2i")[1:] != (0, -1, 0)
    ):
        raise ValueError("hole profile scalar lacks its typed circular dimension")


# the parallel distance points corroborate the independent blind depth value
def DepthScalar(
    Resolved: bytes, ChildEnd: int, MapValue: MapSnapshot, Scalar: NativeScalar
) -> None:
    Cursor = HoleCursor(Resolved, Scalar.name_offset - 8, MapValue)
    Parameter, Placement = ReadDepthRefMut(Cursor, KClassRefKind)
    Points = Placement["points_metres"]
    if (
        Parameter["end"] > ChildEnd
        or Parameter["native_dimension_id"] != Scalar.object_id
        or Parameter["parameter_name"] != Scalar.name
        or Parameter["metres"] != Scalar.value
        or Parameter["value_offset"] != Scalar.value_offset
        or Scalar.operands
        or not IsClose(
            Distance(Points[:3], Points[3:6]), Scalar.value, rel_tol=1e-9, abs_tol=1e-12
        )
    ):
        raise ValueError("hole depth scalar lacks corroborating distance placement")
