# Through holes have no active depth driver

A through hole removes a cylinder as tall as the block. The eight through-all entries in the [simple-hole measurement audit](https://github.com/TryUniCAD/Kit/blob/4ce3123081e39790a0d4ac098aeb236d9d4b3d4f/re/automation/Acceptance/CatalogueSimpleHole/NativeAudit.json) instead report zero for the depth control. Replacing it with the thickness would introduce a dimension that the operator never set.

Use the end condition to select through-all. Keep the inactive depth at zero, omit the blind driver and calculate the removed length from the stock. For a blind hole, use the actual depth and keep the floor below the selected upper face.

See [the explicit design comparisons](../../../../../Changes/Commands/Parts/SolidworksSimpleHoleSolids.md#evidence).
