# A circular cutter has a different upper face index from a polygonal cutter

The prism builder emits both caps before its walls. A full turn of a cylinder visits the lower cap, cylindrical wall and upper cap in meridian order. Taking the second face as the upper opening removes the barrel on a circular tool.

For an upper opening, resolve the unique planar tool surface with the stock end normal and use its face. Check that the retained floor is at the stock thickness minus the depth and carries the correct sense. An open rectangular shell still selects the second prism face.

See the [boundary checks](../../../../../../tests/Convert/Solidworks/HoleSolids/CheckHoleShell.py) and [solid measurements](../../../../../Changes/Commands/Parts/SolidworksSimpleHoleSolids.md#evidence).
