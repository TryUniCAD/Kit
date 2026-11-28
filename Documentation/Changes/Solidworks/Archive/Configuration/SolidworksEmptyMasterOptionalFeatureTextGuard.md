# Guard optional text in the empty sheet-metal master

The isolated empty-master codec and the complete Config-0 codec share a direct-master layout. Both require `has_f1e8` to be zero and `f1e8` to be absent. The layout checks the modeled fields before storing the inherited payload and checks the parsed fields before publishing the direct node. A modeled string with a zero flag fails because the shared feature serializer would omit it.

The disclosed 149-byte native body still replays exactly. The authored 155-byte process case now checks five additional refusals. Read and write both refuse empty and nonempty present text. The writer also refuses a supplied string with a zero flag. The checks preserve parent fields and archive map identities. The existing full-map process still preserves all 118 entries and inverse lookups. [Process and loader evidence](../../../../../re/solidworks/records/ConfigSheetMetalMaster2026.md#optional-feature-text-admission)

The complete Config-0 control replays all 26,055 disclosed bytes with map counter 122. The 22,977-byte authored variation retains its original digest and direct-owner map counter. Six generic refusal cases exercise empty and nonempty present text on read and write, a supplied string with a zero flag, and an enabled flag with missing text on write. A subsequent replay verifies that the valid modeled output and map remain exact.

Broader inherited scalar, text and appearance variation needs a reserved independent native witness. Populated masters, native edit and rebuild verification, and complete Config-0 admission remain open.
