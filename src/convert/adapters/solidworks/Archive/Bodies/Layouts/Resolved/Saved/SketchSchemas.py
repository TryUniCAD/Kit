from types import MappingProxyType

# sketch records need explicit schema admission without extending cold writer layouts
KSketchSchemas = MappingProxyType(
    {
        "moDisplayArcLengthDim_c": (1,),
        "moDisplayCircularPattCntDim_c": (1,),
        "moIntegerParameter_c": (1,),
        "moSkDimHandleCircularPattCnt_c": (1,),
        "moSkDimHandleValG3ArcLength_c": (1,),
        "sgAnglDim": (1,),
        "sgArcHandle": (1,),
        "sgArcLenDist": (1,),
        "sgCircleDim": (1,),
        "sgCircularPattCntDim": (1,),
        "sgEllipseHandle": (1,),
        "sgEntHandle": (1,),
        "sgExtEnt_c": (1,),
        "sgSlot_c": (1,),
    }
)
