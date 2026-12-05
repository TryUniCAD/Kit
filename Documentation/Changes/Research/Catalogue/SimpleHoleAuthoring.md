# Bounded simple-hole authoring

The research catalogue adds a qualification-only hole-simple builder for the
written 40 by 20 by 10 mm block. It creates a typed simple hole at (10,10) on the
semantic top face, with 6 mm diameter, 5 mm blind depth and the written diameter
8 mm edit. A through-all variation is explicit; the 118-degree drill point remains
unsupported and full variation coverage remains incomplete.

Use an explicit authoring case with feature family:holes:simple-hole and diameter_mm,
--capture-mode qualification and --authoring-grid baseline. The proposed 4 through
8 mm interval remains provisional until controlled native boundaries and held-out
cases are measured. Unknown depth/position/orientation/mode requests are refused.

[The scoped contract and process receipts](../../../../re/automation/Acceptance/CatalogueSimpleHole/README.md)
record the 3.56-second actual interop compiler/selector pass and 112 process checks
in 149.74 seconds. No native hole capture or decoder ran. Typed creation and
readback, actual fully defined profile center coordinates, independent cylinder
moments and fresh-owner save/edit/restore/reopen acceptance still require the
exclusive native owner. No portable CAD or production acceptance is established.

[Face selection placement](../../../Gotchas/Research/Authoring/SimpleHolePlacement.md)
and [unique test basenames](../../../Gotchas/Research/Authoring/ResearchTestBasenames.md)
document the relevant API and process-boundary constraints.
