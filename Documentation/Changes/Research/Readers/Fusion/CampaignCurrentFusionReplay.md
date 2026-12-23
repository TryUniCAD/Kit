# Campaign current Fusion reader replay

The campaign replays all 18 existing native baseline/edit archives through the deterministic research CLI on source `017d714975000a2602dd724942d94bc57c4489c2`. Four independent worker processes run strict shards, then strict-first fallback shards. All workers bind the same SDK source digest and unchanged research tool hashes.

Strict reading admits the Move baseline and rejects 17 archives; every strict shard returns exit 3 and retains its explicit outcomes. Fallback reading preserves 18 document/receipt pairs: one strict and 17 partial. These receipts retain `kit.research_read_status: unqualified`. No reader error occurred. Partial custody, a strict projection and native control measurements do not establish complete feature qualification or converted-output acceptance.

The [verification record](../../../../../re/CadCampaign20261204/FusionNative/CurrentResearch/Verification.json), [corpus manifest](../../../../../re/CadCampaign20261204/FusionNative/CurrentResearch/Corpus.json) and [full outcome report](../../../../../re/CadCampaign20261204/FusionNative/CurrentResearch/Report.json) retain exact source/input identities, fingerprints and per-input refusals. The executed driver is retained as a historical artifact and refuses its already-used output location.

To reproduce with unused destinations, use the existing CLI with this manifest and repeat `--asset` for the chosen entries:

```sh
python -m KitCli research --root /path/to/this/check-out --offline fusion \
  --manifest /path/to/this/check-out/re/CadCampaign20261204/FusionNative/CurrentResearch/Corpus.json \
  --asset re/CadCampaign20261204/FusionNative/Inputs/MoveBodyBaseline.f3d \
  --output /tmp/UnusedStrictReplay
```

Add `--allow-partial` for the separate strict-first fallback run. Keep every generated document with its receipt and inspect unresolved evidence. The separately committed [strict Move document](../../../../../re/CadCampaign20261204/FusionMoveSemantics/StrictGate/MoveBodyBaseline.StrictDocument.json) and [sanitized thin intent](../../../../../re/CadCampaign20261204/SolidWorksThinSemantics/Loader/ThinIntent/Implementation/Evidence/DecodedIntent.json) remain the attached decoded data for their respective bounded stages. No PR or completed-feature claim is made by this replay.

The separate [holdout-mode process probe](../../../../../re/CadCampaign20261204/FusionNative/CurrentResearch/HoldoutModeProbe.json) exposes a remaining automation gap: seven selected recipes reject holdout dispatch because each recipe is reserved to a different evidence mode. Mirror prepares in its assigned holdout mode, but the existing Mirror controls have already been used for research. This probe imports no CAD runtime, launches no native process and consumes no held-out archive. A new source-bound same-family lineage workflow is required; changing the mode label or reusing these controls does not supply independent holdout evidence.

The later [accepted Scale replay](../../../../../re/CadCampaign20261204/FusionNative/CurrentResearch/ScaleAcceptedReplay/Verification.json) binds source `6b34384f5fca73e571fd0381d47686fc9f9676fe`. Its four-worker strict shards admit both Move and Scale baselines and explicitly reject the other 16 archives. Separate fallback preserves two strict and 16 partial documents with receipts; all input bytes remain unchanged and no reader error occurs. The original source017 replay above remains historical evidence. The [strict Scale stage](../../../../../re/CadCampaign20261204/FusionScaleSemantics/StrictGate/AcceptedSource.json) attaches the complete decoded JSON/native state as deterministic gzip, independently reproduces 53 strict native comparisons and preserves the edited archive's unknown ACT-tail refusal. Neither baseline completes its feature family.
