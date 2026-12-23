# Missing semantics after offline part replay

## Scope and evidence

The [79-file replay](../../../re/OfflinePartCorpusReplay/README.md) ran existing decoders.
It added no semantic decoding rule.
All observations bind SDK `092fd3152f41aeaf806a19f6470edc0dbfcee6b2` and immutable source hashes.
The bounded offline replay is complete; semantic qualification remains unfinished.

The [SOLIDWORKS ledger](../../../re/OfflinePartCorpusReplay/Semantics/SolidworksGaps.json) contains every unresolved receipt pointer and its source identity.
The [Fusion ledger](../../../re/OfflinePartCorpusReplay/Semantics/FusionGaps.json) binds saved API observations and the separate rejected sketch inputs.
These ledgers describe the pinned baseline output, not universal vendor coverage or proven unknown format rules.
PR #459 subsequently merged at `3148537f5ee87f0a9e867386b6090f41a911e7a9`.
The initial replay did not rerun its changed adapters.
The subsequent [merged-decoder replay](../../../re/MergedDecoderReplay20261204/README.md) executed the same 79 pinned inputs at SDK `8c1b6e8c5aee5a0190730d8507cdb34f1739e17b`: all document bytes and unresolved inventories were identical.
The ledgers remain bound to their original baseline; the follow-up establishes unchanged observations only for this selected corpus.

## SOLIDWORKS priorities

| Priority | Observed gap                                               | Offline next action                                                                                                                    | Additional CAD evidence needed when                                                            |
| -------- | ---------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| 1        | 414 sketch constraints have empty public references        | Trace existing source ownership and marker/reference lookup against saved discovery controls. Review PR #459's alias and join repairs. | Existing captures do not establish entity identity, reference ordering or dimensional meaning. |
| 2        | 225 user-operation occurrences remain native-only          | Inspect the affected option/version branches against existing feature findings. Preserve explicit refusals and source provenance.      | A required feature option or contrasting operation lacks independently measured controls.      |
| 3        | 4,009 sketch geometry records remain native-only           | Separate reference geometry from circle, line, spline, ellipse, arc and unknown records. Reuse established field and frame findings.   | Existing captures lack an exercised geometry branch, placement or relation binding.            |
| 4        | 157 termination-code fields remain uninterpreted           | Separate 129 `native:None` values from 28 numeric-code observations. Trace parser and projection gates.                                | A legal end condition or version branch has no distinguishing control.                         |
| 5        | Four inch dimensions remain ambiguously bound              | Apply existing unique owner, role, unit and display checks. Preserve ambiguity rather than selecting the first candidate.              | Saved evidence cannot distinguish duplicated owners or driving/display roles.                  |
| 6        | 109 reader diagnostics remain                              | Inspect 52 native-name observations and 57 legacy-property-layout diagnostics separately.                                              | The affected historical layout has no independent source inventory.                            |
| 7        | 431 direction/frame/operation evidence requirements remain | Compare already measured discovery controls with source-owned placement and operation records.                                         | Forward/reverse, support-plane, merge/cut or selected-body contrasts are absent.               |
| 8        | 12,010 retained-byte observations remain                   | Classify authored, derived and bookkeeping data using existing findings. Establish which payloads have portable interpretations.       | Regeneration, omission or preservation behavior lacks a controlled application measurement.    |

The 2,449 native-only timeline definitions are not 2,449 unknown feature families.
They contain 919 document/folder rows, 743 sketch references, 281 datums, 222 lights, 57 origins, 225 user operations and two sheet-metal context rows.
All 743 sketch references bind existing neutral sketches.
These classifications do not waive preservation of system or presentation semantics.

The 225 user-operation occurrences use these observed native labels:

| Label     | Occurrences | Label        | Occurrences | Label            | Occurrences |
| --------- | ----------: | ------------ | ----------: | ---------------- | ----------: |
| Extrusion |          38 | HoleWizard   |          38 | Mirror           |          36 |
| LPattern  |          23 | CirPattern   |          16 | Hole Thread      |          11 |
| Sweep     |          11 | Loft         |          10 | Cut-Sweep        |           9 |
| VarFillet |           9 | AdvancedHole |           6 | Cut              |           6 |
| Cut-Loft  |           5 | Helix/Spiral |           4 | Body-Delete/Keep |           3 |

A native-only occurrence can reflect a projection limit rather than wholly unknown grammar.
The label inventory does not establish unsupported families or legal option domains.
The complete ledger retains source hashes, feature paths and representative findings.

The 2,018 native operand-code observations belong to 1,185 constraints.
Of those constraints, 414 have empty public references, accounting for 621 observations.
Another 771 already resolve their public entity references while retaining 1,397 native-code observations.
Entity-ID resolution alone does not establish dimensional meaning.

The 4,009 native-only sketch geometry records have these hints: 1,672 references, 837 circles, 643 lines, 405 native, 351 splines, 58 ellipses and 43 arcs.
Hints do not prove complete geometry interpretation.
The retained-byte count is an overlapping observation count, not unique opaque-byte accounting.

## Fusion priorities

All 22 successful Fusion inputs have saved API observations available for offline comparison.
There are 17 ground-truth samples and five output-depth inspection samples.
The five inspection samples bind source hashes and record depth/volume measurements.
The ledger records each sidecar's hash, sample pointer and evidence limits.

Each successful Fusion receipt has one generic qualification marker.
The reader adds that marker unconditionally; it does not identify a demonstrated grammar defect.
See the [qualification-marker gotcha](../../Gotchas/Research/Readers/Qualification/GenericResearchQualificationMarker.md).
Existing sidecars must be inspected before concluding that a CAD connection is needed.
Their limited fields do not establish exhaustive source preservation or fresh native acceptance.

Five earlier sketch inputs strictly failed and remain outside the 79 successful inputs:

| Input            | Recorded strict failure                                               | Offline next action                                                                  |
| ---------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `baseline.f3d`   | Circle-only profile guard rejects the saved mixed line/circle sketch. | Trace general mixed-sketch projection using existing geometry and relation captures. |
| `coincident.f3d` | Unmodeled semantic entity class.                                      | Locate the exact guarded node and compare the saved cumulative constraint ladder.    |
| `horizontal.f3d` | Unmodeled semantic entity class.                                      | Inspect the existing horizontal-constraint observations and source-bound vocabulary. |
| `radius.f3d`     | Unmodeled semantic entity class.                                      | Inspect radial-dimension bindings and source ownership.                              |
| `vertical.f3d`   | Unmodeled semantic entity class.                                      | Inspect vertical-constraint observations and source-bound vocabulary.                |

The generic four errors omit the offending node/class identity.
Saved API type names do not prove which native node triggered the guard.
The five captures are cumulative, not five independent one-factor controls.
New rules need independent validation; guards must not be weakened to force success.

## Offline work and CAD work

Offline investigation can use immutable stream spans, ownership graphs, existing loader findings and already captured discovery/API evidence.
Corroborated rules can be implemented and checked against untouched holdouts without a live CAD connection.
The 57 selected SOLIDWORKS holdouts must not become training inputs through copying or relabeling.

New CAD captures are needed when existing evidence cannot distinguish a proposed interpretation or cover its option/version domain.
Fresh native acceptance requires healthy controls, open/rebuild, measured geometry, feature inventory, driving edits, restoration, save and fresh-process reopen.
Those application runs remain deferred under the current offline-only instruction.

## Ownership and project status

The [project](https://github.com/orgs/TryUniCAD/projects/1) records `OfflinePartReplayDecode` as Done at its bounded replay exit.
`OfflineSemanticInventory` is Done at the bounded source-bound inventory exit.
`OfflinePartCorpusReplay` is Done at its bounded delivery exit on `25972b2c9ab65b51aff3784bdfec09b5d621bcca`; the [acceptance record](../../../re/OfflinePartCorpusReplay/DeliveryAcceptance.json) preserves exact checks and scoped approval.
The linked part-document and Fusion extrusion scopes remain In Progress.
No feature family is marked Done from decode receipts.

[PR #459](https://github.com/TryUniCAD/Kit/pull/459), owned by Stephen316, merged bounded native/API dialect, sketch alias/join, support-plane, saved-layout and body-owner repairs.
[PR #121](https://github.com/TryUniCAD/Kit/pull/121) and [PR #120](https://github.com/TryUniCAD/Kit/pull/120) retain separate delivery boundaries.
The inventory records these contacts without transferring ownership or claiming their measurements were independently verified here.
Proposed follow-ups require fresh ownership and dependency checks before implementation.
