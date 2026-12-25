from types import MappingProxyType

# these classes share every inherited serializer slot with their measured base classes
KShapeVirtuals: MappingProxyType[tuple[str, int], int | str | None] = MappingProxyType(
    {
        ("mo3DProfileFeature_c", 1000): "moFeature_c.SerializeXmlData",
        ("mo3DProfileFeature_c", 1016): True,
        ("mo3DProfileFeature_c", 1208): "moConcept_c.SerializeLWData",
        ("mo3DProfileFeature_c", 1216): "moConcept_c.SerializeResolvedData",
        ("moCurveInFile_c", 1000): "moFeature_c.SerializeXmlData",
        ("moCurveInFile_c", 1016): True,
        ("moCurveInFile_c", 1208): "moConcept_c.SerializeLWData",
        ("moCurveInFile_c", 1216): "moConcept_c.SerializeResolvedData",
        ("moDisplayCircularPattCntDim_c", 2216): 0,
        ("moDisplayCircularPattCntDim_c", 2264): 0,
        ("moDisplayCircularPattCntDim_c", 2680): 0,
        ("moIntegerParameter_c", 1208): "moNode_c.SerializeLWData",
        ("moIntegerParameter_c", 1216): None,
    }
)
