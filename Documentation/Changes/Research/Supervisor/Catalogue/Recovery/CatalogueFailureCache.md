# Catalogue failure cache and clustered replay

Catalogue decode workers now retain immutable research-only document-stage results and unresolved comparison receipts in the existing research controller store. Cache keys bind input bytes, the SDK source tree, runtime, strict decode options and specification/comparison revisions. Document decoding retains its two-read deterministic check. A comparison-only repair reuses the document stage; an SDK change invalidates that stage. Unsupported exceptions and nonrepeatable results are recorded but are not reusable decode successes. Oversized stage metadata bypasses caching.

Each unresolved reason creates a stable stage/error/native-code/feature-family/revision cluster. The ledger keeps every distinct job/input occurrence, the immutable input, unresolved receipt, aggregate cost and smallest observed input representative. Numeric incidental values are normalized in the signature; original reasons remain in the receipts. This representative is not a minimized reproducer. Cluster state does not establish CAD acceptance.

Use the existing controller and supervisor, with this research checkout as `--root`:

Automatic cache writes require the built-in layout with `Run/Store` and supervisor sessions under `Run/State/sessions`. Other existing decode configurations continue without caching and report the unavailable capability explicitly. Sealed replay refuses a missing authenticated cache store before decoding.

```text
kit research --root C:/Research/Kit controller --store C:/Research/Run/Store failure-status
kit research --root C:/Research/Kit controller --store C:/Research/Run/Store failure-replay --cluster CLUSTER_SHA256
kit research --root C:/Research/Kit supervisor --config C:/Research/Run/Supervisor.json run --idle-seconds 30
kit research --root C:/Research/Kit controller --store C:/Research/Run/Store failure-handled --cluster CLUSTER_SHA256
```

Replay groups occurrences by their retained native bundle and submits one `catalogue.decode` job per affected bundle through the existing controller. `--job JOB_ID` restricts the batch. An unchanged known failure is not resubmitted. Repeated requests for the same cluster/bundle/revision are deduplicated. Each replay has one controller attempt: deterministic or unknown reader failures never request another SOLIDWORKS capture.

Before replay, seal schema 2 requires all original canonical verifier/specification/control source pins to match the capture, then the unchanged canonical `VerifySolid` revalidates every fresh-owner, control, configuration and saved-file guard. A seal binds the capture result/receipt, authoring definition/fingerprint, report, bundle, canonical validator and complete retained case tree. The worker binds every staged artifact and dependency identity to that seal and checks canonical guards again before reading a cached document. Missing or changed evidence refuses reuse. SDK/comparison identities remain separate from this native-capture identity. Original capture paths must remain available; the command does not relocate or rewrite native evidence.

Partial neutral documents publish under `research.partial-neutral.*` in a research envelope containing the exact document JSON string, source/document hashes and unresolved qualification flags. This envelope is not a portable interchange document. They are research evidence, never production writer templates. `completed` remains the controller execution outcome; `decode_unresolved`, `portable_complete: false` and `native_acceptance: not_established` remain explicit. No repair model/provider is configured. Existing bounded desktop infrastructure retry remains unchanged. This first delivery does not classify every unknown native worker failure or add cross-run native capture import; those remain separate work.

Verification on actual CD7 retained artifacts used a fresh cloned controller store, with the original capture/store untouched and no native runner registered. Runtime `3698275` retained eight partial-neutral artifacts and all 448 unresolved issues: cold/warm stage work took 10.816/2.607 seconds, SDK-only invalidation missed both stages, and comparison-only invalidation reused eight documents while recomputing eight comparisons in 2.721 seconds. Unchanged/repeated requests deduplicated. Changed capture fingerprints and staged accepted-result hashes failed once before decoding/publication. Complete original capture/store tree digests were unchanged. The later schema-2 captured-verifier hardening still needs its final controller process rerun after the external native benchmark frees the shared host. These bounded observations do not establish matched throughput or portable conversion acceptance. Current-head CI and configured review remain required.
