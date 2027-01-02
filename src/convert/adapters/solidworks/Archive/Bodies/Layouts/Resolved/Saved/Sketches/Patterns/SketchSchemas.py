# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from types import MappingProxyType

# sketch records need explicit schema admission without extending cold writer layouts
KSketchSchemas = MappingProxyType(
    {
        "moDisplayArcLengthDim_c": (1,),
        "moDisplayCircularPattCntDim_c": (1,),
        "moIntegerParameter_c": (1,),
        "moSkDimHandleCircularPattCnt_c": (1,),
        "moSkDimHandleRadial_c": (1,),
        "moSkDimHandleValG2_c": (1,),
        "moSkDimHandleValG3ArcLength_c": (1,),
        "sgArcHandle": (1,),
        "sgArcLenDist": (1,),
        "sgCircleDim": (1,),
        "sgCircularPattCntDim": (1,),
        "sgEntHandle": (1,),
        "sgExtEnt_c": (1,),
        "sgPntPntDist": (1,),
        "sgSlot_c": (1,),
    }
)
