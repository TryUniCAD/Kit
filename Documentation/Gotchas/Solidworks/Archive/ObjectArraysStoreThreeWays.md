# Loader arrays are stored in three ways

Three similar loader arrays leave different bytes in a save:

- `suObArray::Serialize` stores a count and its objects
- `suObArray::serializePtr` stores a 32-bit presence word first, and the array only when that word is not zero
- `suPtrArray` stores nothing at all, although its serialize call looks the same as the others

The call site shows only a virtual call at slot `0x28`. Find the type in the constructor before choosing a layout. `moMoveCopyBodyData_c` calls a `suPtrArray` at `0x3f0`, and reading a count there shifts every later field by two bytes.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureTools.md) for the evidence and limits.
