# SOLIDWORKS full geometry verification

All 120 admitted midplane and offset-start archives already expose complete planar geometry when the public SDK requests it. No production body-code repair was required. The earlier design-only correlation used `include_brep=False`; its absent volume was **not requested**, not evidence that the full decoder could not project volume. That earlier report remains unchanged.

This scope verifies 80 offset-start archives and 40 midplane archives across 13 cases on accepted reader source `de83a5cbcc75cc50dd616277f75a8352d0ae7c5b`. The source-only snapshot was extracted from that Git commit, contains no Git metadata or vendor software, and matches all eight accepted semantic source pins. `ReaderPins.json` seals its 4,763 source files and the committed research evidence reader.

## Run

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksBossGeometry/VerifyGeometry.py \
  --reader-root /path/to/accepted/source-only-snapshot \
  --evidence-root /path/to/retained/native-evidence \
  --output /path/to/new/external/output \
  --workers 4
```

The native evidence is the same retained private corpus used by [the semantic correlation](../SolidWorksSemantics/README.md). Every bundle and CAD member is SHA-verified against its accepted roster, and the original healthy control pairs remain required. No native application runs during this command. CAD documents remain private because their bookkeeping streams contain home-path strings; they are not patched or copied into tracked fixtures.

## Independent routes

For every archive, the process:

1. Reads with `include_brep=False` and records geometry as not requested. All 120 such reads return no Brep and no body volume.
2. Reads twice with `include_brep=True`, `strict=True` and tessellation disabled. The neutral results must be deterministic.
3. Requires one decoded solid, valid Brep topology and a reciprocal link to the actual neutral design body. It reads volume from `body.topology.volume`, centre from `body.attributes["solidworks.body_centroid_mm"]`, and bounds from `body.topology.bounding_box`.
4. Independently reconstructs a solid from the qualified typed rectangle, actual support plane, decoded live forward depth, signed start offset, reversal and full-depth midplane symmetry. `RectPrismLoop` retains its existing complete source relation/line guards. `GetDistSpan` evaluates the signed interval and `BuildPrism` builds the actual planar topology.
5. Integrates volume and first moments from the reconstructed directed face rings through `ReadPartMass`. No saved mass-cache value enters the reconstruction or integration.
6. Requires a unique same-direction match for every reconstructed and decoded partition face ring. Both solids have six faces, twelve edges and eight vertices. The public and reconstructed volume, centre and bounds must match the independent native reopened measurements.

The SDK's existing `ActivePartMass` also measures from decoded planar rings. `CheckSavedPrism` is designed for an unlinked raw partition and validates with an empty design-body set. A public SDK Brep is already linked to its neutral body, so this workflow validates with the actual design-body IDs and then compares all directed face rings. It does not erase links or change that helper's contract.

## Result

[The full report](Evidence/Report.json), SHA-256 `fcc28aac53531cfbcce946c3d9297e17e073d807e4d9547bbfdfbe56acf8f698`, records 1,200 agreements and zero mismatches. Every full read repeats deterministically. Four independent offline worker processes handled the bounded scope.

The cases cover driving-dimension edits, unchanged baseline saves, inch display, principal-plane changes and reverse-direction variants. They are discovery inputs; none is retroactively designated a heldout. Full CAD acceptance remains unfinished. All native-only records, retained source bytes, source-inventory obligations, generic direction/frame qualification reasons and the existing ancillary property diagnostic remain explicit. No feature or project item is marked Done, no emitted file is accepted and no PR is opened by this scope.

[Summary](Evidence/Summary.json) records the exact source/data/program/report hashes and preserved unresolved reasons. [InputScope.json](InputScope.json) records all 120 native file hashes. Root owns project/register synchronization, complete semantic qualification, holdouts, writing, native acceptance and delivery.
