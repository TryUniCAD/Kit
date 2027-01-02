# Thin revolve keyword recognition

Use the strict SOLIDWORKS reader or `kit decode` on a saved thin revolve.
The timeline now reports a revolution for the saved `Revolve-Thin`
keyword. It retains the native definition, dimensions and source record.
This classification does not establish a portable wall side, thickness,
axis, operation or output body.

The original reader at `218701b09` classified all seven freshly reopened
archives as generic native steps. The new reader recognized the revolution
in all fourteen strict reads with and without boundary geometry. The
[retained control](../../../../../../re/solidworks/CatalogueEvidence/Revolve/ThinWall.SLDPRT)
also passed the public SDK integration check. The independent capture
used [#615](https://github.com/TryUniCAD/Kit/pull/615) at `4d5b51fbf`.
The native report SHA-256 is
`806287f80195e6a1b2c64d01eb137eb5d82e0eeefb8f8aa2fb83080d6e234b8f`.

Stephen316 / Codex owns A08c-ThinRevolveKeyword on
`codex/thin-revolve-keyword`. The thin revolve project item
`PVTI_lADOFJcHKs4BtfoKzhMcX2I` remains In Progress. The bounded exit
requires strict family recognition while preserving the original native
definition across edits and the inch display variant.
