from types import MappingProxyType

# cosmetic threads inherit the same serializer slots as other ordinary features
KThreadVirtuals: MappingProxyType[tuple[str, int], int | str | None] = MappingProxyType(
    {
        ("moCosmeticThread_c", 1000): "moFeature_c.SerializeXmlData",
        ("moCosmeticThread_c", 1016): True,
        ("moCosmeticThread_c", 1208): "moConcept_c.SerializeLWData",
        ("moCosmeticThread_c", 1216): "moConcept_c.SerializeResolvedData",
    }
)
