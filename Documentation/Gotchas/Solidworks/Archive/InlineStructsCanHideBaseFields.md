# Fields of a pointed struct can hide base fields

A feature often reads the members of a data struct in the middle of its own record. Those offsets count from the struct and not from the feature. In `moRadiateRefSurface_c`, the struct offsets `0x08` and `0x28` have the same names as two base feature fields.

If both go into one scope, the later value replaces the earlier one. The bytes are still read, but a change in the first field can no longer be seen. Give the struct its own embedded layout. A changed-bit test finds this mistake, and a completed walk does not.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureTools.md) for the evidence and limits.
