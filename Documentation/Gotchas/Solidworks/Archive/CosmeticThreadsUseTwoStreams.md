# Cosmetic threads use two streams

A part with a cosmetic thread stores a `moCThreadRefEntHolder_c` tree in `Config-0` and the `moCosmeticThread_c` feature in `Config-0-ResolvedFeatures`. `Config-0` is read first. A missing holder layout therefore stops the reader before it reaches any feature, and the message does not name the thread feature.

The instance holder repeats the whole base holder before its own four integers. The group and member counts are signed, but the instance count is unsigned.

The thread depth is `f20` of `moCThreadData_c`, in metres. `f18` is not the diameter. In the measured saves it equals the cylinder radius minus half the thread diameter.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedReaderStops.md) for the evidence and limits.
