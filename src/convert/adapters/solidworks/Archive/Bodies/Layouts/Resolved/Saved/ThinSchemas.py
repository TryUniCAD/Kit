from types import MappingProxyType

# measured thin source classes need explicit schema admission without extending cold writer layouts
KThinSchemas = MappingProxyType(
    {
        "moExtruThin_c": (1,),
        "moSkDimHandleValG2_c": (1,),
        "moThinClosingSurfIdRep_c": (1,),
        "moThinOffsetSurfIdRep_c": (1,),
        "moThinSpec_c": (1,),
        "ThreeDRadiusDim_c": (1,),
        "sgPntPntDist": (1,),
    }
)
