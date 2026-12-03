# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from convert.Geometry.Parasolid import BuildPartModel, ParaHeaderData, SolidFaceData
from convert.adapters.solidworks.Archive.Partition.Current.ReadVertexTable import (
    ReadVertexTable,
)
from interchange.brep.Topology.BrepModel import BrepModel


# proven fin shadow recovery retains its original model and failure boundaries
def ReadShadowModel(DataValue: bytes) -> BrepModel | None:
    try:
        Tables = ReadVertexTable(DataValue)
        HeaderValue = ParaHeaderData(DataValue)
        if Tables is None or HeaderValue is None:
            return None
        BodyData = DataValue[HeaderValue.body_offset :]
        ModelValue = BuildPartModel(Tables, *SolidFaceData(BodyData))
    except (KeyError, ValueError, OverflowError):
        return None
    return ModelValue if not ModelValue.validate() else None
