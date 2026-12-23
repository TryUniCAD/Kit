# Inline line-roster binding repair

The production reader now resolves an `sgLineHandle` through the complete saved line roster before obtaining that line's native identity. The flagged leading member remains in the index space. The separate saved member index is not used as a selector. Out-of-range slots and selected lines with an unprojected native ID refuse at the typed boundary. Existing local-owner, handle-flag, relation-type, short-index-width and unique native-ID guards remain intact.

The only production edit is `src/convert/adapters/solidworks/Sketch/Geometry.py::BindRelations`, SHA-256 `f4add6fd839fc7893489e1f6bfec25413b7cf7aed0e867a456ee7182bccf6e37`. The [P05 loader/selection evidence](../../../solidworks/records/P05TypedRevolveAxisBoundary.md), named `EntIndex` field in [SketchHandles](../../../solidworks/records/SketchHandles.md), and [actual thin/rectangle contrast](../Evidence/RectangleContrast.json) distinguish the raw roster slot from the stable native identity and separate member index. The earlier discovery packet and its frozen source remain unchanged.

## Source-bound thin verification

A separate source-only snapshot contains the 4,764 pinned files from accepted base `de83a5cbcc75cc50dd616277f75a8352d0ae7c5b`, with only `Geometry.py` overlaid. [ReaderPins.json](ReaderPins.json) seals every file. The verifier checks the inventory before and after the process, verifies original bundle/archive hashes and healthy native control pairs, and uses four workers.

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksThinSemantics/RosterRepair/VerifyRosterRepair.py \
  --reader-root /path/to/accepted-base-with-geometry-overlay \
  --evidence-root /path/to/original/private/native-evidence \
  --output /path/to/new/external/output \
  --workers 4
```

Each real archive follows its complete configuration map through the actual profile/sketch tags. Existing production `ReadGeoSpansMut` now successfully binds its horizontal relation to raw slot 0, whose saved member index and native ID are both 1. The actual relation type agrees with independently reopened native API readings in all 40 files. Each full public SDK read also repeats deterministically, and all 200 prior scalar/geometry comparisons still match.

[The report](Evidence/Report.json), SHA-256 `f0446e12f41923c67c27e5c36082e9d0414aea9c8bd5d1af6de9a7bb1e7d9926`, retains all 40 full-profile refusals at the next unsupported sketch-state boundary. It does not relax `Regions.ReadRegionStart`, the open contour, `moThinSpec_c`, body ownership or the neutral thin-wall contract. No complete thin feature is claimed.

## Real archive compatibility

The existing SOLIDWORKS core and sketch-dimension integration packages passed 315 cases in 44.44 seconds. Their 54 existing optional-corpus skips remain explicit. The existing extent/reversal/public-body integration paths passed 28 further cases in 8.75 seconds.

`tests/Convert/Solidworks/SketchDimensionRecords/LineRosterGuardTests.py` uses the committed native P03 archive. It changes an actual owned relation selector to the flagged leading row or the first out-of-range row, rebuilds a complete archive in memory, and checks typed refusal plus continued unqualified public fallback. Both final cases passed in 1.02 seconds. The source archive is hash-verified; no private CAD fixture is published. The test participates in existing pytest collection and the repository's normal complete-suite planning path.

[ProcessChecks.json](Evidence/ProcessChecks.json) records the actual commands, results, source hashes and remaining limits. [SourcePins.json](SourcePins.json) binds the production patch and final guard tests. Source-bound thin results use the isolated base-plus-one-file snapshot; broad compatibility results use the shared campaign checkout. No native session, provider setup, vendor binary analysis or emitted CAD acceptance ran for this repair. Root owns accepted commit, central status synchronization and delivery.
