# SOLIDWORKS campaign semantic correlation

Acceptance remains unfinished: zero fully decoded features, no completed conversion and no native acceptance of Kit output.

This scope reads the 28 admitted discovery cases and all 268 native archives from the frozen `c002199a9bd492c77eb3392940468f92bf7cc7a4` capture. It preserves the original 28 decoder-result objects and their unresolved outcomes. `InputScope.json` pins the three native reports, three independent verification receipts, 28 CAD-only bundles and 28 original decoder results. `NativeTruth.json` retains only the relevant native API measurements; private paths and full native reports stay outside the repository.

`Correlate.py` uses the public `open_document` reader twice per archive, validates byte hashes and the exact native file roster, checks healthy control pairs, and correlates dimensions, raw scalar spans, operation fields, sketch frames, world line geometry and body summaries with the independently reopened API observations. It separately counts retained native bytes and unresolved reasons. A comparison mismatch is retained as a finding, not converted to successful decoding.

The tool seals the source and data dependencies in `SourcePins.json`. The public reader eagerly imports other format modules, so the verified run uses a private source-only snapshot to keep concurrent independent source edits from changing the run. The guard checks every source/data digest before and after the batch and refuses an imported repository module absent from that roster.

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksSemantics/Correlate.py \
  --reader-root /path/to/private/source-only-snapshot \
  --evidence-root /path/to/retained/native-evidence \
  --output /path/to/unused/output
```

The source-only snapshot contains authored repository code and data, no vendor software and no Git metadata. The native evidence directory contains `NativeReport-18ee1928.json`, `NativeReport-Batch2.json`, `NativeReport-Batch3.json` and the `Batch1` through `Batch3` bundle/result directories. The command never contacts a CAD application.

## Located defects and bounded repairs

- End code 6 was retained as `native:6`, with symmetry omitted. The reader now uses the existing `mid_plane` vocabulary and full-depth symmetric interpretation.
- Offset starts were omitted, and the first enumerated length could substitute the start-offset dimension for the forward depth after a save. The complete native rectangle cursor now resolves both live display owners independently.
- The persisted start selector is 5, normalized by the loader to API start selector 3. The saved start-direction flag supplies the offset's sign.
- The existing terminal base-boss proof could not complete these nonordinary end records, so first-body operations remained joins. The repaired complete cursor allows that existing ownership proof to supply `create`.
- Axis 2 was excluded even when the complete top datum and sketch frame agreed. It now receives the same orthonormal, right-handed, canonical-datum and origin checks as axes 1 and 3.

The repair passed all 120 native inputs in the two repaired scopes: 40 midplane and 80 offset-start. These are discovery cases and variants; they are not retroactively called held-out samples.

## Prior loader knowledge

- [Serialize.md](../../solidworks/records/Serialize.md), sections 1 and 2, establishes the signed i32 end-condition and reverse fields, midplane forcing a single end, and the offset start's display-parameter/direction branch. Raw start types 4 and 5 normalize to type 3; this repair admits the exercised modern type-5 display branch only.
- [Answers.md](../../solidworks/records/Answers.md), question 4, records end code 6 as MidPlane and distinguishes its branch from vertex/body reference branches.
- [Existing scope start reader](../../../src/convert/adapters/solidworks/Resolved/Scope/BossExtent.py) already reads the type-5 display branch for a separate two-feature scope. The campaign's display mode remains independently checked rather than copied from that scope.
- [Sketch dimension fields](../../solidworks/SketchDimensionFields.md) distinguishes actual authored scalars from derived depth/display copies.

Those findings provide grammar authority. Native measurements on build `34.4.1.1011` exercise the current source path. The current native corpus still needs a frozen same-family held-out qualification before any broader support claim.

## Remaining evidence

All archived samples retain native-only records, retained bytes and independent-source/native-candidate acceptance obligations. Thin-wall and two-direction definitions, body-volume projection, native field domains, complete source inventory and emitted-file acceptance remain open. The API's cut `ReverseDirection` flag and the neutral physical extrusion reversal use different conventions; they must not be equated without accounting for the cut's direction. The current comparison uses the stored native direction code for that flag.

The private native archives contain user/home-path strings in bookkeeping streams. They are not copied into tracked fixtures and are not byte-patched. Native fixture publication requires independently saved clean controls and appropriate native readback. The existing public real-archive integration suite checks compatibility and contradictory owned-axis rejection separately.
