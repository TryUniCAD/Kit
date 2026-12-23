# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from convert.adapters.solidworks.Container.Parasolid import DecodeBrep
from convert.adapters.solidworks.Core.Partition.Current.Attributed.ReadActiveSolid import (
    ReadActiveSolid,
)
from convert.adapters.solidworks.Core.Partition.Current.ReadShadowModel import (
    ReadShadowModel,
)
from interchange.brep.Topology.BrepModel import BrepModel


# successful general and fin shadow reads stay authoritative before additional typed recovery
def ReadActiveModel(DataValue: bytes) -> BrepModel | None:
    ModelValue = DecodeBrep(DataValue)
    if ModelValue is not None:
        return ModelValue
    ModelValue = ReadShadowModel(DataValue)
    if ModelValue is not None:
        return ModelValue
    try:
        return ReadActiveSolid(DataValue)
    except (KeyError, ValueError, OverflowError):
        return None
