# Single rectangle boss scene

Open a saved SOLIDWORKS part with the strict SDK reader or `kit decode`.
For a single resolved rectangular boss the reader uses the active
configuration, one body atom and the resolved environment alias to place
the scene folder and its lights before the following folder. The same
keyword checks as the [circle scene](CircleSceneTimeline.md) preserve
the unnamed, unused exploded views entry in document metadata.
Other operation layouts keep the existing projection.

The reader at `6d1a6945930abc79d960ab12deff63889c0da8aa` matched all
152 ordered Run31 inventories against the independent saved SOLIDWORKS
reopens. The uncombined branch still showed 133 rounded width differences.
With [the dimension fix](https://github.com/TryUniCAD/Kit/pull/618),
local combined reader `cb42f60424abc1d862a913711c6f2442b68bba6b` matched
all 152 inventories and all 3,952 selected field checks. Verifier
`0d857f80f051900a37f9c37b4c2cc327dcc5e4db` required both results.
All four first boss operation integration checks passed. Scene payload
semantics and complete native qualification remain open.

The archive comparison for the P03 control now matches 56 nodes and
reports 183 unresolved issues, including 24 native-only records. The
rectangle sketch keeps its native owner ID, source span and constraints.
The neutral rectangle mapping report changes only its unresolved timeline
inventory for four P03 variants. Both results reflect the scene order and
the transfer of the unnamed exploded views entry to document metadata.
[The queue run](https://github.com/TryUniCAD/Kit/actions/runs/52168882008)
identified the expectations that still used the previous inventory.
