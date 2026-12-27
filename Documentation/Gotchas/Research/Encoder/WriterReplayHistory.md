# Keep intermediate writer decisions for downstream replay

The original rebuild result dropped the handoff decision pins. Packing replay omitted the history when it reconstructed the handoff. Retaining only the last digest therefore left downstream consumers unable to reproduce the pinned result.

Keep the ordered files outside the output directories and pass the same list to [both downstream commands](../../../Changes/Research/Writers/OwnerMeasurement/RetainedWriterReplay.md). Reordering or losing a decision requires stopping the replay.
