# One-shot direction comparison in the owner store

Use this entry point for a private comparison of the
[frozen two-depth cohort](PrincipalBossDirectionComparisonProof.md).
Run it under the owner account in an isolated workspace with restricted
access to the store. A request is for offline measurement comparison only.

```powershell
python -IB re/automation/InferenceGrid/Authoring/Independent/DirectionOwnerCheck.py --request PATH --request-sha256 SHA256
```

The owner supplies a pinned JSON object with these fields.

| Field | Required input |
| --- | --- |
| `operation`, `rule_id` | `compare-direction-once`, `principal-boss-direction-4` |
| `store` | Existing private directory with the independent verifier's Exposure.sqlite3 |
| `split`, `split_sha256`, `frozen_revision` | Frozen split file, SHA-256 and full commit |
| `binding`, `binding_sha256` | Capture binding and SHA-256 |
| `reader`, `captures` | Clean pinned reader checkout and existing source folder |
| `exposure`, `exposure_sha256` | Complete GapExposure history and SHA-256 |
| `snapshot` | Owner snapshot named by that history |
| `capture_roots`, `archive_roots`, `selections` | Complete history directories and prior selection paths supplied to GapExposure.Gather |
| `fixture` | Required for actual saves, omitted for simulations. Use the [capture evidence handoff](DirectionCaptureEvidence.md). |
| `read_roots` | Nonempty list covering prior reader output directories |

Use absolute paths. The owner must attest the history and its scope.
Keep the ledger and prior history across failures. Any entry in the store
named `Stop.json` holds a check at its next stop boundary.

The verifier regenerates the exposure inventory before observing and
before reporting. Current ledger tokens must match the history plus this
check's reservations. Preflight checks request and measurement pins and
reader cleanliness before consuming the cohort. For real saves, the prior
evidence roster must still reproduce the frozen plan.

The first transaction consumes the split, requests, binding and archive
identities. The next consumes the exact geometry and resolved stream
identities before prediction. Conflicts across workers block the run.
A failure or interruption after consumption never frees those identities.
A new history snapshot must include earlier reservations.

The owner retains rows under `DirectionChecks/<binding_sha256>.json`.
Standard output carries the status, diagnostic scope and, for completed
comparisons, the synthetic flag and report hash. Exit 0 means agreement.
Exit 3 means held, incomplete or disagreed. Keep interrupted or partial
reports private. A report without a matching successful receipt cannot
substitute for a completed run.

The ledger checks depend on the supplied inventory. They cannot detect
an omitted external disclosure, authenticate an operator, or turn the
comparison into a blind verdict. The normal rule gate, family history
and independent original replay are still required. No runtime, model,
rule publication or production acceptance is authorized here.

## Collecting the twelve saves

Use the [direction fixture owner](DirectionFixtureOwner.md) for a separately authorized private cohort. Keep its process receipts with the owner. Never mix them into the binder folder.

## Process checks

The private Windows smoke used a synthetic frozen split and simulated
archive and observer outputs. It exercised agreement, repeated use,
a conflicting worker, disagreement and retry, process interruption and
retry, a stop before reservation, release of that stop and history drift.
Only the owner report contained the twelve rows. No native case ran.

## Preparing private evaluation rows

The owner can now [reconcile a completed report](DirectionEvaluationCustody.md) against the ledger without running the observer again.
