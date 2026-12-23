# Reference coordinate-system axis orientation

The reference corpus builder now chooses the X and Z flip arguments from each selected edge's actual start vertex. The requested coordinate basis remains X = +Y, Y = −X and Z = +Z. Matching an unordered pair of edge endpoints no longer silently chooses the edge's native direction.

The independent verifier checks the complete selected endpoint pairs, persistent identities, requested basis, inferred Y axis and each flip against the selected directed edge. It does not accept a different basis or waive flip checks.

Use the existing source-pinned `RunReference.py prepare --recipe ref-csys` and three fresh `RunReference.ps1` phases after compiling the accepted revision. Existing source receipts and failed captures remain immutable. The original source `0153f4d4cf9bdbab4be3dd10ef8d44d6348d3f2f` selected a downward Z edge with no flip; all three captured rungs consequently failed the requested basis. The [observations](../../../../re/CadCampaign20261204/ReferenceNative/Window1919/CoordinateSystemRefusal.json) are retained.

The initial local process check correctly refused the uncommitted source. Committed-source process checks and native compilation/capture are recorded separately under `re/CadCampaign20261204/ReferenceNative/AxisOrientation`. Native success, semantic decoder acceptance and feature completion are not established by this authoring repair.
