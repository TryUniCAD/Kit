from types import MappingProxyType

# thread records need explicit schema admission without extending cold writer layouts
KThreadSchemas = MappingProxyType(
    {
        "ThreeDdiameterDim_c": (1,),
        "moCThreadCacheData_c": (1,),
        "moCThreadData_c": (1,),
        "moCThreadInstanceId_c": (1,),
        "moCosmeticThread_c": (1,),
        "moCylinderRef_w": (1,),
    }
)
