from types import MappingProxyType

# sketch curve and size classes need explicit schema admission on the saved path only
KSketchSchemas = MappingProxyType(
    {
        "moDisplayArcLengthDim_c": (1,),
        "moSkDimHandleValG3ArcLength_c": (1,),
        "sgAnglDim": (1,),
        "sgArcLenDist": (1,),
        "sgEllipseHandle": (1,),
        "sgSlot_c": (1,),
    }
)
