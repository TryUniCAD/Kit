# Saved sketch intent in generated parts

Use `open_document` with `include_brep=False` for generated files without a readable Parasolid payload. For supported sized rectangles the reader checks the saved origin and coincidence before rebuilding the sketch anchor. For a supported two-stock cut it checks stock ownership and solid type before projecting bodies, then reads the undimensioned circle without inventing a driving radius.

A [conflicting atom reference](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/ConflictingStockAtomReference.md) keeps the fallback body. The separate-body projection covers two disjoint stocks and one round through cut.

Offline conversion checks passed for three generated cuts and four sized rectangles. Pointing the second boss at the first stock's atom in each cut suppressed the separate bodies and the cut selection. These checks do not qualify edited sizes for native publication.
