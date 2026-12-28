# Streaming a digest can omit the input size check

The original bounded byte reader rejected inputs above 256 MiB. Moving to a digest over an open file handle preserved identity checks but removed the implicit bound. A 268,435,457-byte file with a correct digest was accepted by the standalone manifest branch at `b830eafd0f`.

A size check alone also allowed an initially valid input to grow during hashing. A 256 MiB fixture consumed 257 MiB before rejection. A same-size edit with restored timestamps could escape the metadata comparison entirely. Keep ordinary writers out with retained read handles and bound the read loop to the checked file size.

Apply the bound to the shared input identity check before either route hashes files. Use the [boundary exercise](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/ObservationBoundary.md) to check both routes. A stale digest alone cannot exercise this refusal because it also fails on a reader without a size limit.
