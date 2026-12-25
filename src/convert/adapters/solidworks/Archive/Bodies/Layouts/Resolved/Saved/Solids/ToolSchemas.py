from types import MappingProxyType

# solid feature classes stay out of the cold writer until a saved record proves them
KToolClasses = (
    "Chamfer_c",
    "moCombineBodies_c",
    "moDelFace_c",
    "moDeleteBody_c",
    "moDome_c",
    "moDraft_c",
    "moMirrorSolid_c",
    "moMoveFace_c",
    "moScale_c",
    "moShell_c",
)

# operands need the same explicit admission as the features that own them
KToolSchemas = MappingProxyType(
    {
        **dict.fromkeys(KToolClasses, (1,)),
        "moCompSurfaceBody_c": (1,),
        "moCoordSysRef_w": (1,),
        "moDeleteBodyData_c": (1,),
        "moDerivedSurfIdRep_c": (1,),
        "moDirectionSpec_c": (1,),
        "moDraftSurfIdRep_c": (1,),
        "moFilletSurfIdRep_c": (1,),
        "moMatrixIndexHelper_c": (1,),
        "moSolidRef_w": (1,),
        "moSurfaceIdRep_c": (1,),
        "suUIntArray": (1,),
    }
)

# every solid feature inherits the ordinary extrusion slots for its node level data
KToolVirtuals: MappingProxyType[tuple[str, int], int | str | None] = MappingProxyType(
    {
        (NameValue, SlotValue): TargetValue
        for NameValue in KToolClasses
        for SlotValue, TargetValue in (
            (1000, "moFeature_c.SerializeXmlData"),
            (1016, True),
            (1208, "moConcept_c.SerializeLWData"),
            (1216, "moConcept_c.SerializeResolvedData"),
        )
    }
)
