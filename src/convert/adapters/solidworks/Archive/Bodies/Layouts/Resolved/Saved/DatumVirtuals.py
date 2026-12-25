from types import MappingProxyType

# reference geometry owners inherit profile dispatch while scaler parameters inherit length dispatch
KDatumVirtuals = MappingProxyType(
    {
        ("moCoordSys_c", 1000): "moFeature_c.SerializeXmlData",
        ("moCoordSys_c", 1016): True,
        ("moCoordSys_c", 1208): "moConcept_c.SerializeLWData",
        ("moCoordSys_c", 1216): "moConcept_c.SerializeResolvedData",
        ("moRefAxis_c", 1000): "moFeature_c.SerializeXmlData",
        ("moRefAxis_c", 1016): True,
        ("moRefAxis_c", 1208): "moConcept_c.SerializeLWData",
        ("moRefAxis_c", 1216): "moConcept_c.SerializeResolvedData",
        ("moRefPoint_c", 1000): "moFeature_c.SerializeXmlData",
        ("moRefPoint_c", 1016): True,
        ("moRefPoint_c", 1208): "moConcept_c.SerializeLWData",
        ("moRefPoint_c", 1216): "moConcept_c.SerializeResolvedData",
        ("moDisplayDim_c", 2680): 0,
        ("moScalerParameter_c", 1208): "moNode_c.SerializeLWData",
        ("moScalerParameter_c", 1216): None,
    }
)
