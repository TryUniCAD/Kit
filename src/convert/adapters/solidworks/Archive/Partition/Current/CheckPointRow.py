# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from convert.Geometry.Parasolid import KLengthScale, TopologyRecord
from convert.adapters.solidworks.Archive.Partition.ReadXmtVector import ReadXmtVector
from convert.adapters.solidworks.Archive.Partition.XmtNode import XmtNode


# a replacement vertex must reach the same typed point that supplies its actual geometry
def CheckPointRow(
    OffsetValue: int, NodeValue: XmtNode, Record: TopologyRecord | None
) -> None:
    Expected = tuple(
        NodeValue.Integer(FieldName) + 1
        for FieldName in ("attributes_features", "owner", "next", "previous")
    )
    Position = tuple(
        CoordValue / KLengthScale for CoordValue in ReadXmtVector(NodeValue, "pvec")
    )
    if (
        Record is None
        or Record.point is None
        or Record.offset != OffsetValue
        or Record.attribute != NodeValue.IndexValue + 1
        or Record.references != Expected
        or (Record.point.x, Record.point.y, Record.point.z) != Position
    ):
        raise ValueError("current vertex point differs from its typed ownership")
