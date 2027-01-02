from types import MappingProxyType

# reference geometry classes need explicit schema admission without extending cold writer layouts
KDatumSchemas = MappingProxyType(
    {
        "moAlongCurveRefPointData_c": (1,),
        "moCompEdge_c": (1,),
        "moCompRefPoint_c": (1,),
        "moCompVertex_c": (1,),
        "moCoordSys_c": (1,),
        "moDisplayDim_c": (1,),
        "moEdgeRef_c": (1,),
        "moFaceCenterRefPointData_c": (1,),
        "moLineCSysAxisData_c": (1,),
        "moLineRef_w": (1,),
        "moPerLinePtRefPlnData_c": (1,),
        "moPointRef_w": (1,),
        "moRefAxis_c": (1,),
        "moRefPoint_c": (1,),
        "moRefThreePtsData_c": (1,),
        "moScalerDim_c": (1,),
        "moScalerParameter_c": (1,),
        "moTwoPtsAxisData_c": (1,),
        "moVertexRef_c": (1,),
    }
)
