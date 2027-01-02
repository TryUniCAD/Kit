# Loader addresses are not the read order

A listing sorted by address can show a record in the wrong order, because the compiler moves branches.

- `moScale_c` reads the array at `0x838` last, although the call has a low address
- `moDirectionSpec_c` stores its later flags only when the first flag is set, which a flat listing does not show

Follow the jumps, and check for backward ones, before writing down the order.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureTools.md) for the evidence and limits.
