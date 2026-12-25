from types import MappingProxyType

# solid feature classes stay out of the cold writer until a saved record proves them
KToolClasses = (
    "moEmboss_c",
    "moSplit_c",
    "Fillet_c",
    "Chamfer_c",
    "moCenterOfMassRefPoint_c",
    "moCenterOfMass_c",
    "moCombineBodies_c",
    "moDelFace_c",
    "moDeleteBody_c",
    "moDome_c",
    "moDraft_c",
    "moExtendRefSurface_c",
    "moExtruRefSurface_c",
    "moMirrorSolid_c",
    "moMoveCopyBody_c",
    "moMoveFace_c",
    "moOffsetRefSurface_c",
    "moPlanarSurface_c",
    "moRadiateRefSurface_c",
    "moRuledSrfFromEdge_c",
    "moScale_c",
    "moShell_c",
    "moThicken_c",
)

# operands need the same explicit admission as the features that own them
KToolSchemas = MappingProxyType(
    {
        **dict.fromkeys(KToolClasses, (1,)),
        "moCompSurfaceBody_c": (1,),
        "moConstraintCoincLineAtAnglePlaneRefplaneData_c": (1,),
        "moConstraintCoincPlaneRefplaneData_c": (1,),
        "moConstraintMidPlaneRefplaneData_c": (1,),
        "moConstraintPrllPlnTanOneCylinderRefplaneData_c": (1,),
        "moConstraintRefplaneInterfaceData_c": (1,),
        "moCoordSysRef_w": (1,),
        "moDelFaceData_c": (1,),
        "moDeleteBodyData_c": (1,),
        "moDerivedSurfIdRep_c": (1,),
        "moDirectionSpec_c": (1,),
        "moDraftSurfIdRep_c": (1,),
        "moFacePtRefPlnData_c": (1,),
        "moFilletSurfIdRep_c": (1,),
        "moMatrixIndexHelper_c": (1,),
        "moPTSRefPlnData_c": (1,),
        "moRefPlaneAngleGeom_c": (1,),
        "moRefPlaneCoincidentGeom_c": (1,),
        "moRefPlaneMidPlaneGeom_c": (1,),
        "moRefPlaneTangentGeom_c": (1,),
        "moBottomEdgeIdRep_c": (1,),
        "moExtendRefSurfaceData_c": (1,),
        "moMoveCopyBodyData_c": (1,),
        "moOffsetSurfData_c": (1,),
        "moRadiateSurfIdRep_c": (1,),
        "moRefPlaneParallelGeom_c": (1,),
        "moSegmEdgeIdRep_c": (1,),
        "moRadiateEdgeIdRep_c": (1,),
        "moTopEdgeIdRep_c": (1,),
        "moEndEdgeIdRep_c": (1,),
        "moPlanarSurfIdKeeper_c": (1,),
        "moEdgeSurfIdKeeper_c": (1,),
        "moRadiateOrigEdgeIdRep_c": (1,),
        "moStartEdgeIdRep_c": (1,),
        "moCircleRef_w": (1,),
        "moExtendRefSurfIdKeeper_c": (1,),
        "moExtruRefSurfIdKeeper_c": (1,),
        "moOffsetRefSurfIdKeeper_c": (1,),
        "moConstSurfRef_w": (1,),
        "moDerivedEdgeIdRep_c": (1,),
        "moGeneralCurveRef_w": (1,),
        "moOrderedFaceArray_c": (1,),
        "moShellSurfIdRep_c": (1,),
        "edgeRadiusObject_c": (1,),
        "faceRadiusObject_c": (1,),
        "edgeParamsObject_c": (1,),
        "moFaceBlendSurfIdRep_c": (1,),
        "moFaceBlendItemPair_c": (1,),
        "moFaceBlendItem_c": (1,),
        "moSimpleEdgeIdRep_c": (1,),
        "moSolidRef_w": (1,),
        "moSurfaceIdRep_c": (1,),
        "suUIntArray": (1,),
        "moVertDim_c": (1,),
        "su_CDWordArray": (0,),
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
