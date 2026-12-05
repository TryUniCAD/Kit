# Coordinate axes follow selected native edge direction

## Expectation

Selecting an edge by its two endpoint coordinates also selects the direction in which those endpoint coordinates were supplied.

## Actual behavior

The reference corpus searches for an unordered endpoint pair. In three independent discovery rungs, the selected vertical edge ran from the upper vertex to the lower vertex. `InsertCoordinateSystem(false, false, false)` therefore produced Z = −Z and Y = +X, while the independent requested basis required Z = +Z and Y = −X. All three native phases completed, but independent geometry verification rejected the result.

The [official API contract](https://help.solidworks.com/2022/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFeatureManager~InsertCoordinateSystem.html) provides separate axis flip arguments and selection marks 1, 2, 4 and 8 for origin, X, Y and Z. Passing false preserves the selected direction.

## Workaround

Retain endpoint-set identity checks, inspect each chosen edge's native start and end vertices, and explicitly flip the edge when its direction opposes the requested axis. Independently verify the selected references, flip flags and requested right-handed basis. Preserve the [original failed captures](../../../../../re/CadCampaign20261204/ReferenceNative/Window1919/CoordinateSystemRefusal.json); correcting authoring does not qualify a decoder or erase a refusal.
