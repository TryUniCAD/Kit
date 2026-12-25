from types import MappingProxyType

# arc length displays share the angular display slots rather than the distance display slots
KSketchVirtuals: MappingProxyType[tuple[str, int], int | str | None] = MappingProxyType(
    {
        ("moDisplayArcLengthDim_c", 2216): 0,
        ("moDisplayArcLengthDim_c", 2264): 0,
        ("moDisplayArcLengthDim_c", 2680): 1,
    }
)
