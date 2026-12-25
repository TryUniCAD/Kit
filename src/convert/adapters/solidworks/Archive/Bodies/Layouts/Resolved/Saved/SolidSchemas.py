from types import MappingProxyType

# solid feature records need explicit schema admission without extending cold writer layouts
KSolidSchemas = MappingProxyType(
    {
        "moICE_c": (1,),
        "moPlaneRef_w": (1,),
    }
)
