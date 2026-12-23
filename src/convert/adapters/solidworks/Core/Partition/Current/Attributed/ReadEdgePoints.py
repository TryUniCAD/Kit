# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Partition.ReadXmtVector import ReadXmtVector
from convert.adapters.solidworks.Archive.Partition.XmtNode import XmtNode


# both endpoints of a line edge must be selected through the witnessed halfedges
def ReadEdgePoints(
    Nodes: Mapping[int, XmtNode], EdgeValue: XmtNode
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    FinValue = Nodes[EdgeValue.Integer("halfedge")]
    First = Nodes[FinValue.Integer("vertex")]
    Second = Nodes[Nodes[FinValue.Integer("other")].Integer("vertex")]
    return (
        ReadXmtVector(Nodes[First.Integer("point")], "pvec"),
        ReadXmtVector(Nodes[Second.Integer("point")], "pvec"),
    )
