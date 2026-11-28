# Guard optional text in the empty sheet-metal master

The isolated SOLIDWORKS 2026 empty-master codec requires `has_f1e8` to be zero and `f1e8` to be absent. `ReadCfgMaster` rejects a present optional string after its private parse and before returning a node. `WriteCfgMaster` applies the same guard before allocating an output writer. A modeled string with a zero flag also fails because the shared feature serializer would omit it.

The disclosed 149-byte native body still replays exactly. The authored 155-byte process case now checks five additional refusals. Read and write both refuse empty and nonempty present text. The writer also refuses a supplied string with a zero flag. The checks preserve parent fields and archive map identities. The existing full-map process still preserves all 118 entries and inverse lookups. [Process and loader evidence](../../../../../re/solidworks/records/ConfigSheetMetalMaster2026.md#optional-feature-text-admission)

The guard applies to the isolated master reader and writer. Broader inherited scalar, text and appearance variation needs a reserved independent native witness. Populated masters, native edit and rebuild verification, and complete Config-0 admission remain open.
