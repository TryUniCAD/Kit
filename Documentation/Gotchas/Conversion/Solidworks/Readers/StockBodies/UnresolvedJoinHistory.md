# Unresolved joins still need native history

An inconsistent keyword stream invalidates the regenerated join. Discarding all design data and keeping only the configuration and diagnostic also fails document validation. Both read modes reached this failure in [shard 4](https://github.com/TryUniCAD/Kit/actions/runs/53252115127/job/164911614572) and [shard 5](https://github.com/TryUniCAD/Kit/actions/runs/53252115127/job/164911614629) on candidate `c184902494cb84802e8fef4bbe92486937693d2c`.

Keep the native feature identifiers, names, order and classes for inspection in partial mode. Leave their definitions unset and omit solved geometry and driving parameters. The `sldprt.joined_unresolved` diagnostic identifies the failed proof. Strict mode still rejects the archive. Keep the same document validator for both modes.
