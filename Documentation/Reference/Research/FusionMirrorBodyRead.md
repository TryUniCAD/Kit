# Read the bounded Fusion body mirror

## Scope

The checked profile contains one XY rectangular sketch, one positive untapered extrusion, and one noncombined body mirror.
The defining datum is the component YZ origin plane.
The original and reflected solids remain separate.
The sketch requires one coincidence and two driving dimensions. The [class versions](../../Changes/Ci/Testing/Refusals/MirrorSchemaDiagnostics.md) must match the checked profile.

The mirror definition retains exact source and result identities, its plane selection, and live count and stitch-tolerance bindings.
The source dimensions and extrusion remain in the feature history.
The reader checks source references, dependencies, current geometry, mass caches, names, and all four snapshot roles.

## Procedure

Use a checkout that includes [PR #515](https://github.com/TryUniCAD/Kit/pull/515).
The SDK includes the [central bindings](../../../re/CadMirrorStrict20261205/CentralBindings.patch.xz). Do not apply the historical patch again.

For a source within the bounded profile, run:

```sh
kit decode /path/to/Source.f3d --output /path/to/Decoded.json
```

A successful decode contains three history features and two bodies.
The result retains `fusion.read_only`.
Fusion writing and export qualification remain unavailable for this mirror definition.

If strict decoding refuses the source, retain the diagnostic and original file.
Do not remove an opaque-field or trailing-stream guard to obtain success.
The exposed edited save is refused because its ACT stream has an unexplained tail.

## Evidence and limits

The [change entry](../../Changes/Fusion/Readers/FusionBodyMirrorProjection.md) records the implementation boundary.
The [source-bound replay](../../../re/CadMirrorStrict20261205/Evidence/Report.json) records comparisons with the existing native controls.
Those controls were exposed during research and do not establish unused same-family qualification.
Internal compute-control constraints are not a complete enum mapping.
Complete Mirror API coverage, native output acceptance, and editable conversion remain unfinished.

The [historical field comparison](../../Changes/Fusion/Records/FusionActMirror.md#mirror-schemas) checks five earlier layouts against independent records.
The older and current occurrence path layouts can reproduce identical bytes.
Keep the exact schema gate until migration and semantic qualification have independent evidence.
