from types import MappingProxyType

# projected curve classes need explicit schema admission without extending cold writer layouts
KCurveSchemas = MappingProxyType(
    {
        "moHelix_c": (1,),
        "moRefCurve_c": (1,),
        "moWireEdgeIdRep_c": (1,),
        "suObArray": (1,),
    }
)
