# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from types import MappingProxyType

from convert.adapters.solidworks.Archive.Partition.KernelShapes import KKernelShapes

# local synthesis needs only resident kinds with proven planar or periodic ownership
KLocalShapes = MappingProxyType(
    {
        KindValue: KKernelShapes[KindValue]
        for KindValue in (
            12,
            13,
            14,
            15,
            16,
            17,
            18,
            19,
            29,
            30,
            31,
            50,
            51,
            70,
            74,
            79,
            80,
            81,
            82,
            98,
        )
    }
)

# owned local bodies add only their typed bookkeeping declarations and values
KOwnedShapes = MappingProxyType(
    dict(KLocalShapes)
    | {
        KindValue: KKernelShapes[KindValue]
        for KindValue in (70, 74, 79, 80, 81, 82, 98)
    }
)

# generated records must stay within the bounds of the current local reader
KLocalLimit = 4096

# local body framing carries its own role outside partition and history data
KLocalDescription = b": TRANSMIT FILE created by modeller version 3701250"
