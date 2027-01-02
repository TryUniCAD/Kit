from types import MappingProxyType

# hole features inherit the same serializer slots as their extrusion base
KHoleVirtuals: MappingProxyType[tuple[str, int], int | str | None] = MappingProxyType(
    {
        ("moSketchHole", 1000): "moFeature_c.SerializeXmlData",
        ("moSketchHole", 1016): True,
        ("moSketchHole", 1208): "moConcept_c.SerializeLWData",
        ("moSketchHole", 1216): "moConcept_c.SerializeResolvedData",
    }
)
