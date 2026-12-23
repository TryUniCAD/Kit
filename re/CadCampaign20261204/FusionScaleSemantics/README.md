# Saved Fusion body scale semantics

The campaign scale baseline and its parameter edit now project an actual `BoundScale` through the existing legacy research reader.
The model factor remains a live reference from `d6` to the user parameter `scale_factor`, not a value recovered from the historical authoring ledger.

| State                | Factor | Center mm | Source body                   | Final volume mm³ | Final area mm² | Bounds maximum mm |
| -------------------- | ------ | --------- | ----------------------------- | ---------------- | -------------- | ----------------- |
| Baseline             | 2      | 0,0,0     | SeedBody from SeedExtrusion   | 64000            | 11200          | 80,40,20          |
| Saved parameter edit | 2.1    | 0,0,0     | same anchored historical body | 74088            | 12348          | 84,42,21          |

## Source and independent truth

`NativeTruth.json` retains the sanitized native phase-B readbacks and the exact archive SHA-256 values.
The source report was captured on Fusion build `2706.1.17` at revision `3a1eff011` with its complete revision recorded in that JSON.
The baseline and edit were independently rebuilt and reopened in the native application.
No native application was used by this decoder replay.

`Decode.py` reads both real archives through `ReadFusionDoc`, checks repeat-decoding equality and runs 114 explicit comparisons with the native observations.
It records the typed feature, parameters, expression dependencies, center selection, historical source selection, reconstructed final body and boundary model.
The existing scale geometry reader validates the derived prism against its exact saved ASM body handle and topology.
The output retains the document's unresolved diagnostics.

```sh
.venv/bin/python re/CadCampaign20261204/FusionScaleSemantics/Decode.py --output /tmp/KitScaleSemanticsNew
```

The output must be unused.
`Evidence/Report.json` records the tested revision, exact working source hashes, native report hash, deterministic comparisons and strict CLI refusals.
`Evidence/ScaleBodyBaseline.json` and `Evidence/ScaleBodyEditScaleFactor.json` retain the actual decoded semantic data.

## Selection framing defect and repair

The old and new scales both use the same validated uniform factor layout and mode-4 body-selection proxy.
Both descriptor families have a mode-8 header.
The six legacy controls use repeated proxy markers `01010000`.
The two new archives use repeated `04010000` markers, the existing target-style selection serialization branch.

`ScaleInputs.py` now selects the existing strict branch from the repeated proxy markers.
It refuses arbitrary or inconsistent markers before projection.
The existing proxy mode, descriptor, support, helper, anchor, namespace, source ownership, component scope and final-cache checks remain required.
No native graph class alias, schema admission, fallback or tolerance changed.
The save condition that chooses between these two observed marker families remains unestablished.
This bounded reader recognizes existing validated forms and does not claim an exhaustive marker domain.

The origin center resolves through scale backend 319, descriptor 315, terminal 318, native origin point 38 and its reciprocal component-origin collection.
The factor binding is 306 and owns model parameter 305.
The selected descriptor is 311, anchor 302, body 296 and preceding extrusion 264 in component 3, scope 33, history 35.
These are decoded identities from these files, not constants in production code.

## Verification and unfinished domains

The maintained real-archive checks passed 14 cases: two new archives, four malformed or inconsistent marker archives, six legacy scales and two existing refusal controls.
The six legacy scales include nonuniform factors, a reserved old holdout, two source bodies and a construction-point center.
These controls establish compatibility. They are not new independent holdouts for the campaign's target-style selection branch.
The test module participates in the repository's existing complete pytest suite and merge-queue planning.

Before the named-schema prerequisite, both actual public `kit decode` invocations refused strict decoding with no output and no `--partial` flag:
`Unknown native Fusion entity class D45FD6C4-161B-4240-BFAC-83A7C2C97A0C in segment 0, object 304`.
The legacy document retains `fusion.history.partial` and an assembly MetaStream count diagnostic.

This is a source-bound semantic stage, not a fully decoded feature or qualified conversion.
Complete source sketch design intent, typed scale graph schema, every native domain, same-family reserved holdouts, generative writing and native conversion acceptance remain open.
The decoded bodies are research evidence, and no new native acceptance was claimed from them.

## Exact named scale schema prerequisite

The existing `EntityCodec/Vocabulary/NativeClasses.xz` already typed the version-3 scale fields before this campaign.
The original strict failure came from the named graph vocabulary, not missing payload decoding.
This work therefore reports **zero new typed bytes**.
The saved-only `SavedScaleClasses.json` publishes the exact independently checked class grammar for named graph admission.
It must equal the pre-existing native catalog schema and does not join `AuthorSchemas`.

The nine own fields are `cacheScaleFactor`, `refPoint`, `scaleFactor`, `scaled`, `sketchTrackingRef`, `uniformScaling`, `xScaleFactor`, `yScaleFactor` and `zScaleFactor`.
Saved schema XML confirms this lexical order, class GUID, base GUID and version `3`.
The public reflection metadata records all nine members with option mask `51`.
`PEntity.Properties 304` independently confirms their current values and all target identities after reopening the exact baseline.
`SchemaNativeTruth.json` retains the sanitized response, control measurements and original report/XML hashes.
The read-only native probe preserved the input hash, closed every owned document and returned Fusion idle and healthy.

`SchemaFreeze.json` binds the candidate before its eight-archive verification.
`Evidence/SchemaCandidateProof.json` forces that exact candidate instance into the real component profile, consumes all 72 own field values and reconstructs every scale payload.
Every metadata and bulk segment also reconstructs exactly.
The six legacy controls include the nonuniform axis-factor branch.
`Evidence/SchemaFrozenProof.json` preserves the earlier ambient-catalog verification separately.
The initial rejected candidate guessed the empty vector's target as `ComponentDataRef`.
The declared public type is `EntityDataRef`; the corrected candidate and the rejected hypothesis are both retained.
The empty-vector cases do not qualify sketch scaling with nonempty tracking references.

Named graph admission requires the exact saved version, base and class space, with no opaque scale or inherited group.
Unknown version `4` remains explicit opaque data in the partial container reader and is refused by the named graph.
A real archive with one appended scale payload byte remains refused.
No global semantic class check, authoring schema, output writer or other feature admission changed.

Both current strict CLI probes now reach the next actual gate:
`Native Fusion projection requires a sketch followed by one extrusion`.
`Evidence/NamedSchemaAdmission.json` binds the current source hashes and these refused outcomes.
This is a named graph prerequisite, not complete scale feature or native-document acceptance.
