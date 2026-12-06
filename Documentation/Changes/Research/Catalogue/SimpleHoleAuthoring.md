# Bounded simple-hole authoring

The research catalogue adds a qualification-only hole-simple builder for the
written 40 by 20 by 10 mm block. It creates a typed simple hole at (10,10) on the
semantic top face, with 6 mm diameter, 5 mm blind depth and the written diameter
8 mm edit. A through-all variation is explicit; the 118-degree drill point remains
unsupported and full variation coverage remains incomplete.

Use an explicit authoring case with feature family:holes:simple-hole and diameter_mm,
--capture-mode qualification and --authoring-grid baseline. Controlled 4/6/7.25/8 mm cases are measured; a continuous 4 through
8 mm discovery interval remains unqualified. Unknown depth/position/orientation/mode requests are refused.

[The scoped contract and process receipts](../../../../re/automation/Acceptance/CatalogueSimpleHole/README.md)
record the 3.56-second actual interop compiler/selector pass and 112 process checks
in 149.74 seconds. Those initial process checks ran without CAD or a decoder. The later native
retest evidence below measures typed creation/readback, fully defined profile
center coordinates, independent cylinder moments and fresh-owner readback. No portable CAD or production acceptance is established.

[Face selection placement](../../../Gotchas/Research/Authoring/SimpleHolePlacement.md)
and [unique test basenames](../../../Gotchas/Research/Authoring/ResearchTestBasenames.md)
document the relevant API and process-boundary constraints.

[The repaired source-bound native retest](../../../../re/automation/Acceptance/CatalogueSimpleHole/NativeEvidence.md) qualifies four bounded cases, 20 archives and 48 parametric witnesses on composed ed830. All four cases and all20 decoded archives remain unresolved; the accepted owners used eight planned forced exits and zero graceful exits. Both failed readback attempts and all original source823 rejected outcomes remain retained. Discovery, broader hole variants and product acceptance remain open.
