# Hole support axis is not the physical cut direction

A hole's saved `DRVector.line3d.parametricDirection` can be positive Z while the native API reports drilling in negative Z. Treating the vector as the physical cut direction reverses the intended hole for the campaign's simple blind controls.

The three saved baseline/diameter/depth cases select the same outward top face through complete `BoundFaceRecipe` operands. `DRPoint` and `DRVector` share its UV offset. Both placement points reconstruct from the actual plane origin and axes; they do not equal the plane origin itself. The saved vector matches that face's outward axis.

For this measured branch, the complete current cavity has a reversed cylindrical face, two owned circular trims, a mouth on the selected support and a floor at the live blind depth inward from it. Its actual mouth-to-floor displacement agrees with native drilling direction; actual source/current volume difference agrees with the live cylindrical removal. This is derived from typed topology and geometry without a mass cache or authoring ledger.

Keep the stored support axis, selected face orientation and physical cut direction distinct. Require all measured controls and ownership before applying this bounded interpretation, and refuse other flip, inside, support, tip and termination modes until independently qualified. The three observations do not prove a universal `isFlipDir` Boolean rule.

See [the source-bound research report](../../../../../re/CadCampaign20261204/FusionHoleSemantics/Evidence/Report.json) and [the native comparison procedure](../../../../../re/CadCampaign20261204/FusionHoleSemantics/README.md). No feature or conversion acceptance is claimed.
