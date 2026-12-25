# A planar surface keeps its id record in the base feature

The atom feature base ends its id arrays with a 16-bit word. For most features it is zero. For planar and extruded surfaces, and the tools that extend or offset them, it is not zero and an id keeper object follows.

The planar surface then has its own array at `0x7b8`. It is a plain object array and not a second copy of the keeper.

`moRefSurface_c` can also say that its bodies are stored elsewhere while it lists none. The flag matters only when the body count is not zero. The reader refuses that case, because no save shows it.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureTools.md) for the evidence and limits.
