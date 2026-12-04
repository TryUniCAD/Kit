# Thin source grammar promotion

The existing source reader now closes the seven measured thin-related schema-1 classes for MO19000 native saves. This bounded delivery adds typed graph grammar. Neutral thin-wall intent, open-profile projection and semantic body binding remain separate unfinished work.

## Production boundary

The seven changed source files are:

- `Archive/Bodies/Layouts/Resolved/Saved/SavedLayouts.py`
- `Archive/Bodies/Layouts/Resolved/Saved/SavedDimFields.py`
- `Archive/Bodies/Layouts/Resolved/Saved/SavedRefFields.py`
- `Archive/Bodies/Layouts/Resolved/Saved/ThinSchemas.py`
- `Archive/Bodies/Layouts/Resolved/SketchFields.py`
- `Archive/Bodies/Layouts/Resolved/DimensionFields.py`
- `Archive/Bodies/Layouts/Resolved/ResolvedVirtuals.py`

Paths are relative to `src/convert/adapters/solidworks/`. ThinSpec, thin feature, two thin surface identities, point-pair distance, its handle and the radius dimension retain exact measured field widths and source owners. Source contexts admit only schema 1. Cold contexts do not admit the new classes, and source-only distance/radius/array branches retain explicit cold refusals. The existing version gate rejects versions other than MO19000.

Thin virtual slots identify the actual root feature for graph reads. `ReadExtrude` still requires concrete `moExtrusion_c`; all 40 thin roots refuse that semantic path. No adapter, neutral model, body projector or native writer changed. The actual unclassified ThinSpec fields and both live thickness controls remain intact. Eight stale D6 display caches remain separate values.

## Verification

[ReaderPins.json](ReaderPins.json) seals 4,765 files: accepted `de83a5cbcc75cc50dd616277f75a8352d0ae7c5b` plus the prior line-roster repair and these seven source files. The source-only snapshot adds the new schema registry. The original source snapshot is unchanged.

[The production report](Evidence/SourceRead.json) records:

- 40 complete public `ReadNativeLink(ReadSource=True)` graphs, each repeated deterministically
- exact graph fingerprint equality to the [frozen research closure](../Evidence/Closure.json), retaining its 760 native comparisons
- 40 cold refusals and 40 ordinary-extrusion semantic refusals
- 40 document JSON roundtrips and zero semantic thin body bindings
- before/after hashes for all pinned source files, all four original native bundles and the independent native truth

[The public comparison](Evidence/PublicComparison.json) checks the original SDK process. [The final bridge](Evidence/PublicBridge.json) binds its 40 public document fingerprints to the final source revision. Every complete public document remains byte-for-byte identical as serialized JSON. The direct SDK has no `kit.research_read_status` key in either version; this absence is recorded, not called a preserved literal marker or treated as qualification. Research qualification remains explicitly false.

Existing real rectangle, line, revolve, body, reversal, extent and selector/owner negative checks run through the existing suite. [Checks](Evidence/Checks.json) records exact outcomes. New private-file acceptance runs through the explicit four-worker process, not an optional skip or a new CI lane. No private native archive is published. Remote corpus availability and integration-suite registration for these 40 private files remain unresolved and are not claimed as passing CI coverage. No secrets or private fixtures are forwarded to CI.

## Commands

Use unused outputs and the final frozen source snapshot:

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksThinSemantics/Loader/Production/VerifySource.py \
  --reader-root /private/tmp/KitThinSourceGrammarSplitPinned20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --output /private/tmp/NEWThinSourceVerification
```

`VerifyPublic.py` runs the original reader in a separate process against the candidate report. `AuditPrivateStreams.py` reports only stream names, sizes, hashes, counts and sensitivity flags. It emits no string values or native stream bytes.

## Fixture privacy

[The stream audit](Evidence/StreamPrivacy.json) examines all 160 whole streams required by `ReadNativeLink`: Config-0, ResolvedFeatures, ModelHeader and CMgr for each original archive. Forty-eight contain home/user paths and known actor tokens; 112 contain absolute drive paths. No email-like marker was detected. Absence of these patterns is not a full privacy proof for the other streams. No whole-stream fixture publication is proposed or authorized. Native bytes remain unchanged and private; no scrubbing or byte patching was used.

## Remaining work

[The intent/body contract](../ProductionContract.md) remains a separate proposal. It requires actual open-profile constraints, D1/D5/D6 parameter references, explicit thin mode, source-owned body identity and generative geometry. Isolated second-control edits, unclassified fields, same-family holdouts and all applicable CAD acceptance remain open. There were no CAD calls and zero fully decoded features in this delivery.
