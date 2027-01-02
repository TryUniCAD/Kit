# Feature input ownership

The pinned reader is `8111dfd408625474b1e3d2784498f3374dbb80c6`.
The registry replay uses the owner code at `c1d50132dc1ba48a28b0e58b443745d8908f21c8`.
The [historical failure inventory](https://github.com/TryUniCAD/Kit/blob/research/failure-classes/FailureClasses.md#reader-graph)
identifies 15 recipes. All 15 already return `read` on the pinned reader when replayed with that owner code.

| Mechanism | Saved evidence | Native comparison |
| --- | --- | --- |
| Selected face owner | The compact face record has one primary surface followed by boundary identities and a local generation trailer. The first owner can differ from every boundary owner. | `delete-patch-face/structure.json` reports the chamfer alone. `delete-face/structure.json` checks the same-owner case. |
| Sketch face support | The nested component uses the same local unit and part as the enclosing model. Its face record supplies the earlier producer. | `loft-cut/structure.json` and `pattern-mirror/structure.json` report the seed feature as the support sketch parent. |
| Extrusion end plane | Termination code 4 reaches a local `moPlaneRef_w` wrapper with a feature ID and creation stamp. | All four `extrude-up-to` roles name the saved end plane. The `split-body` roles check the shared wrapper layout. |
| Absorbed hole sketch | The hole's `DissectableChildren` ID names a sketch that starts at the end of the hole's physical record. | The four roles each for `hole-simple`, `hole-depth-qualification`, and `hole-support-qualification` list the sketch as a hole input. |
| Display-only reference | A scanned numeric pair can match a feature-tree ID with no corresponding saved feature record. | `move-face/training_b.json` and `move-face/validation_b.json` report the seed feature alone. |

These are confirmed reader rules for the recorded layouts. Other face layouts
and class aliases without an admitted local component record remain outside
the face support rule. An unresolved reference retains the compatibility path.
The checks use recorded native observations and offline SDK reads.
