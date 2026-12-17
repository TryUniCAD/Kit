# SOLIDWORKS exact rectangle sketch dimensions

Strict SOLIDWORKS inspection now reads rounded rectangle widths and heights
from their typed driving dimension records when the display text was the only
available public value. Read a supported native part through `open_document`
or `kit decode` and inspect the sketch parameters. The exact length uses
millimetres, the parameter still carries its original display text and its
provenance points to the native scalar in the owning stream.

The rule requires both saved distances and the matching sketch and feature
identities. Each recovered scalar must agree with the single perimeter edge
selected by its local point handles. Existing native scalars take precedence.
An ambiguous owner or inconsistent native geometry leaves the existing
inspection fallback in place. The supported branch uses the generation-19000
ordinary rectangle parser.

The SDK replay covered 48 exact archive hashes from runs 28, 31 and 34.
All 48 widths differed from their display text and agreed with the respective
native reopen measurement after projection. This included blind bosses,
midplane, two-direction and offset-start extrudes with edited widths
and plane and inch variants. A pinned SDK integration replay changed the
display text and independently changed the binary scalar while retaining the
source geometry. The first replay recovered the exact value and the
second preserved the unqualified display fallback.

These checks cover the named scalar and owning constraint. Full feature
qualification and independent native acceptance remain open.

[Native field trace](../../../../../re/solidworks/WriterResearch/RectangleDims.md)
 ? [Retained measurement comparisons](../../../../../re/solidworks/WriterResearch/RectangleScalarRecovery.json)
 ? [SDK integration replay](../../../../../tests/Convert/Solidworks/SketchDimensionRecords/RectScalarTests.py)
