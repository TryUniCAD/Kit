# Archived research evidence and SOLIDWORKS controls

This archive preserves the research inputs and historical observations used by
[the research delivery PR](https://github.com/TryUniCAD/Kit/pull/766).
It adds no executable code. The reports describe their original runs and do
not establish acceptance of the current reader or writer.

## Inspect the controls

Use the repository root as the starting directory. In
`re/solidworks/SavedEdit20261207/Manifest.json`, resolve each case file and
measurement relative to the manifest. Compare their raw SHA-256 digests with
`sha256` and `measurement_sha256`. For the end-mode and primary extrusion
controls, compare each fixture with `source_sha256` in
`re/solidworks/CatalogueEndModes/Fixtures/Evidence.json` and
`re/solidworks/Fixtures/ExtrusionPrimary/Manifest.json` respectively.

Keep the controls in the research workspace. Never use them as writer inputs
or templates. Historical capture paths and revisions identify the original
environment. The archive alone cannot reproduce those runs.

## Verification

All 68 imported files matched the Git blobs in
`c2c0508cafbc60dd8ce84086b93a75307b5161f8`. All 44 JSON records parsed.
The 24 manifest checks covered eight saved parts, their eight measurement
records and eight extrusion fixtures. The separate depth-cache fixture was
checked against its Git blob only. No CAD application ran.
