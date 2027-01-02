from types import MappingProxyType

# projected curves inherit the same serializer slots as other body features
KCurveVirtuals: MappingProxyType[tuple[str, int], int | str | None] = MappingProxyType(
    {
        ("moHelix_c", 1000): "moFeature_c.SerializeXmlData",
        ("moHelix_c", 1016): True,
        ("moHelix_c", 1208): "moConcept_c.SerializeLWData",
        ("moHelix_c", 1216): "moConcept_c.SerializeResolvedData",
        ("moRefCurve_c", 1000): "moFeature_c.SerializeXmlData",
        ("moRefCurve_c", 1016): True,
        ("moRefCurve_c", 1208): "moConcept_c.SerializeLWData",
        ("moRefCurve_c", 1216): "moConcept_c.SerializeResolvedData",
    }
)
