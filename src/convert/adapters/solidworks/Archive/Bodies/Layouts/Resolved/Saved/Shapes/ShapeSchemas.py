from types import MappingProxyType

# sketch shape classes need explicit schema admission on the saved source path only
KShapeSchemas = MappingProxyType(
    {
        "mo3DPlaneBackedUpData_c": (1,),
        "mo3DProfileFeature_c": (1,),
        "moCurveInFile_c": (1,),
        "moDisplayCircularPattCntDim_c": (1,),
        "moIntegerParameter_c": (1,),
        "moSkDimHandleCircularPattCnt_c": (1,),
        "moSkIntersectInfo_c": (1,),
        "sg3DPlaneHandle": (1,),
        "sgCircularPattCntDim": (1,),
        "sgParabolaHandle": (1,),
    }
)
