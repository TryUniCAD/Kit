# The helix taper size is stored only for a real taper

`moHelix_c` stores a fourth display dimension only when the taper angle is larger than `1e-6` in either direction. No count or flag announces it. A reader that always expects it, or never does, loses its place in the stream.

An untapered helix can store the angle as negative zero, so do not test for equality with positive zero bytes.

No measured save has a taper. The rule comes from the loader alone.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedReaderStops.md) for the evidence and limits.
