from types import MappingProxyType

# hole and face classes need explicit schema admission without extending cold writer layouts
KHoleSchemas = MappingProxyType(
    {
        "moCompFace_c": (1,),
        "moCompSolidBody_c": (1,),
        "moEndFace3IntSurfIdRep_c": (1,),
        "moFromSktEnt3IntSurfIdRep_c": (1,),
        "moSingleFaceRef_w": (1,),
        "moSketchHole": (1,),
        "sgPntPntHorDist": (1,),
        "sgPntPntVertDist": (1,),
    }
)
