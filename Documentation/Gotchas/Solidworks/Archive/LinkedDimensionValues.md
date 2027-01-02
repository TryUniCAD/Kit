# Linked dimensions share one parameter in the configuration stream

Two linked sketch dimensions do not hold separate values. Both point to one `moLengthParameter_c`, which is stored in the configuration stream and not in ResolvedFeatures. A reader that admits this class only in ResolvedFeatures stops in the configuration.

Read the value from the parameter. Each dimension also stores a displayed copy in `fad0`. In three of the eight measured saves one displayed copy was one unit in the last place below the parameter. SOLIDWORKS reports the parameter value.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedReferenceGeometry.md) for the evidence and limits.
