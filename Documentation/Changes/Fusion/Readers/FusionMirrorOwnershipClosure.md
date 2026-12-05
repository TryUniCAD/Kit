# Close mirror ownership and neutral geometry checks

The mirror reader now checks the component cache collection and snapshot serializer in both directions.
A snapshot serializer cannot reference the live body collection.
The cache collection must reference its component and its own snapshot serializer.

The reader also checks attribute ownership in the retained mirror end state.
A later current state does not replace this check.
Both retained result states require complete, disjoint body ownership and reciprocal attribute chains.

Neutral mirror validation now requires an absent Boolean operation and exact reflected geometry.
Both result bodies must own complete, separate cuboid topology.
Straight edge carriers, planar face boundaries, body counts, bounds, volume, and area must agree.
Two coincident positive-X cuboids cannot pass as a source and its YZ reflection.
These checks also apply after neutral JSON reconstruction.

## Verification

The [repair evidence](../../../../re/CadMirrorStrict20261205/Evidence/OwnershipRepair/Report.json) identifies the tested source revision and exact SDK overlay.
The real-archive integration suite includes three snapshot-owner contradictions and an exclusive historical attribute mutation.
It also includes a valid B-rep with equal-volume coincident solids and a contradictory neutral Boolean operation.
The initial repaired suite passed 38 checks.
Scoped Pyright, Mypy, steering, and formatting checks passed for 53 Python files.

Unused same-family qualification and broader loader-domain evidence remain unfinished.
The edited ACT tail remains refused.
Writer refusal and the research unqualified marker remain unchanged.
