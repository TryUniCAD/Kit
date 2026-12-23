# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Set as SetValue

from convert.Geometry.Parasolid import RecordTables


# only a closed dimensional fin graph keeps unchecked rows out of edge and vertex order
def CheckFinLinks(
    FinIds: SetValue[int],
    Edges: SetValue[int],
    Vertices: SetValue[int],
    Tables: RecordTables,
) -> None:
    Referenced = (
        {Tables.coedges[IndexValue].references[5] for IndexValue in FinIds}
        | {Tables.coedges[IndexValue].references[8] for IndexValue in FinIds}
        | {Tables.edge_uses[IndexValue].references[0] for IndexValue in Edges}
        | {Tables.vertex_uses[IndexValue].references[1] for IndexValue in Vertices}
    )
    if Referenced - FinIds - {1}:
        raise ValueError("recovered topology uses an unqualified fin dependency")
