# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections.abc import Set as SetValue

from convert.Geometry.Parasolid import GeomChainLinks, RecordTables
from convert.adapters.solidworks.Archive.Partition.Current.CheckRankRows import (
    CheckRankRows,
)


# projection ranks must depend only on the already qualified consumed row sources
def CheckUsedRanks(
    Tables: RecordTables,
    Edges: SetValue[int],
    Points: SetValue[int],
    Curves: SetValue[int],
    Surfaces: SetValue[int],
) -> None:
    if Tables.edge_uses.keys() - Edges:
        for NextIndex, PrevIndex in ((2, 1), (4, 5)):
            CheckRankRows(
                Edges,
                {
                    IndexValue: (
                        Record.references[NextIndex],
                        Record.references[PrevIndex],
                    )
                    for IndexValue, Record in Tables.edge_uses.items()
                },
            )
    if Tables.points.keys() - Points:
        CheckRankRows(
            Points,
            {
                IndexValue: (Record.references[2], Record.references[3])
                for IndexValue, Record in Tables.points.items()
                if len(Record.references) >= 4
            },
        )
    if Tables.curves.keys() - Curves:
        CheckRankRows(Curves, GeomChainLinks(Tables.curves))
    if Tables.surfaces.keys() - Surfaces:
        CheckRankRows(Surfaces, GeomChainLinks(Tables.surfaces))
