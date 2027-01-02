# A sweep twist needs its type

The sweep choices are embedded in `moSweep_c` at +0x820. The twist type is the `i32` at +0x278 of that block. The angle in radians is at +0x280 and the same twist in turns is at +0x288.

The loader reads the two twist dimensions only for types 8 and 9. For another type those objects are not in the stream, and a reader that expects them loses its place. A sweep without twist has type 0 and no twist dimension.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureChoices.md) for the evidence and limits.
