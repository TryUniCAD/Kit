# Hole snapshots include selected face roots

A hole snapshot does not contain only the source stock and its two sketch sheets.
The measured baseline has six passive roots and 251 typed records.

The roots are the hole tool, two selected predecessor faces, stock tool, profile sheet and sketch sheet.
The selected face roots have separate containing bodies later in the physical allocation.
Treating every body record as a top-level solid misreads these support caches.
Assuming that all roots are the first body records also selects the wrong entities.

Resolve each passive identifier through its exact live cache owner.
Follow complete typed references from each saved root.
Require disjoint ownership and coverage of all records except the ASM header.
Measure each role against its historical face, stock or hole controls.
Retain its original naming and sketch attributes.

The baseline's six role closures contain 29, 27, 27, 99, 34 and 34 records.
These counts are observed evidence, not a reconstruction template.
[The replay record](../../../../../../re/CadHoleStrict20261205/README.md) records the source-bound proof and refusal checks.
