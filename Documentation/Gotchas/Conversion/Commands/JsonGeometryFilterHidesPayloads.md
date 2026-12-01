# A JSON geometry filter can hide a retained record

A Kit JSON source can carry a B-rep or tessellation payload separately from
its projected geometry. Filtering a lightweight inspection view omits both
the requested geometry and matching retained records. Conversion previously
gave that filtered view to the writer, so a writer could accept the source
without seeing the excluded record.

SDK conversion now checks the full Kit JSON source before applying filters.
It refuses another target format when the filter would exclude a retained
record. The built-in Kit JSON writer can still export the filtered view.

[Conversion behavior and process coverage](../../../Changes/Commands/Publication/JsonConversionPayloadIntake.md)
