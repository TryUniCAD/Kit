from types import MappingProxyType

# solid features resolve the same inherited node slots as the ordinary extrusion
KSolidVirtuals: MappingProxyType[tuple[str, int], int | str | None] = MappingProxyType(
    {
        ("moICE_c", 1000): "moFeature_c.SerializeXmlData",
        ("moICE_c", 1016): True,
        ("moICE_c", 1208): "moConcept_c.SerializeLWData",
        ("moICE_c", 1216): "moConcept_c.SerializeResolvedData",
    }
)
