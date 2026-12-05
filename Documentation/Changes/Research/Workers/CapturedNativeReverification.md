# Captured native reverification

Task `A08c-CaptureReverification`, owned by Codex on
`codex/capture-reverification-import`, adds supplemental controller intake for
SOLIDWORKS captures rejected by an earlier verifier. It depends on the desktop
checkpoint implementation and separately qualified verifier changes.

Run `re/automation/InferenceGrid/Authoring/ImportCaptured.py` with the installed
Python 3.14 environment and `--request REQUEST.json --output NEW_DIRECTORY`.
The request has schema `1` and these required fields:

| Field                                | Meaning                                                                 |
| ------------------------------------ | ----------------------------------------------------------------------- |
| `original_run`                       | Original catalogue directory containing its Store and NativeCheckpoints |
| `producer_root`, `producer_revision` | Preserved producer checkout and full Git SHA                            |
| `verifier_root`, `verifier_revision` | Trusted corrected verifier checkout and distinct full Git SHA           |
| `producer_result_sha256`             | Expected hash of the original accepted controller artifact              |

The command reproduces the original checkpoint verdict with the original
producer, verifies its controller receipt, and inspects every checkpoint again
with the corrected verifier. Source rosters, source bytes, capture bindings,
controls, ownership evidence and every original checkpoint file must match.
Every corrected case must pass the canonical verifier. Failed verification
publishes no supplemental controller success.

The new store receives a completed `capture.catalogue.solidworks.reverified`
job, separate producer and verifier provenance, the original accepted artifact,
a full reverification artifact and independently hashed bundles. Four decoder
jobs are queued for four recovered cases. `ImportResult.json` identifies the
accepted receipt and `decoder_config`. Run the existing supervisor with that
configuration to consume the queued decoder jobs. No CAD process is launched.

The original run, failed qualification records, plans and checkpoints remain
unchanged. This is native evidence recovery, not portable format acceptance.
`portable_complete` remains false. Original source and evidence paths must still
exist; relocation is not supported. The workflow currently supports complete,
non-exhausted SOLIDWORKS desktop checkpoints only. It refuses overlapping groups,
partial rosters and captures that remain rejected by the corrected verifier.

Verification: the installed Python 3.14.6 environment accepted four recovered
neutral draft cases and fifteen archives at
`D:/KitRuns/NeutralDraftControllerImport02`, with controller receipt
`3635241886dc0ede4e6279db91843ea62fef0246ad8b15b55a1f02dd592ee730`.
This initial process proof preceded the added controller-receipt preservation
check; final revision-bound evidence remains pending. The first attempt used
Python 3.13 without pywin32 and failed during ordinary output intake; its
artifacts remain preserved separately. Shared-suite process refusal coverage
is in `ImportRefusalTests.py`; no native capture is used by those checks.
