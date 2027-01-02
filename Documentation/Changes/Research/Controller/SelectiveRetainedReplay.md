# Selective retained capture replay

Task `A03-SelectiveReplay` is owned by Stephen316, with T3 Code Codex session
`e88d2edd-f0fa-4295-965a-e8294647f433`, on `fix/automator-evidence-reuse`.
It depends on the existing A03 ledger, A08 capture receipts and deterministic SDK
readers. No native resource is reserved. The bounded exit is revision-bound process
coverage, current-head CI and configured review; native conversion acceptance and
merge-queue acceptance remain separate.

## Behavior

Reader source identities now follow the selected SDK reader's Python imports,
package initializers, shared interchange and option contracts, and JSON/XZ resources.
They include source bytes rather than timestamps. Type-checking-only imports do not
become runtime dependencies. Parsing and import-resolution caches are keyed by
content and the current module inventory; hashes and resource inventories are
rechecked. Shared and cross-format dependencies actually reached by an import stay
in the identity. Fusion therefore retains some SOLIDWORKS dependencies. This is
whole-file stage reuse, not per-feature incremental decoding.

The existing native readers retain exact SDK revisions, corpus pins, options and
source-drift checks. Their new receipts identify `ReaderSources.py`; the native
receipt verifier recognizes that policy and still verifies historical receipts
against their original whole-SDK policy. Resident inference fingerprints follow
its actual research imports instead of every research script. Resource changes
remain invalidating. Existing resident sessions still require restart after a Git
revision change, even if an offline retained replay can reuse an earlier result.

Catalogue decoding and rescans select the existing SDK reader directly, with the
same options and model validation, rather than discovering every format and
writer. The existing lazy-export mechanism now keeps a FreeCAD format constant
from eagerly importing its writer. Fusion's reader imports its format root before
its projection bridge to avoid a formerly masked import cycle. Public SDK APIs and
the interchange schema are unchanged.

## Retained replay usage

Run from a clean, committed SDK and research checkout, using unused output paths:

```sh
python re/automation/InferenceGrid/Authoring/ReplayRetained.py Status.json \
  --reader-root /path/to/Kit --output /tmp/Replay.json \
  --feature family:sketchlines:corner-rectangle

python re/automation/InferenceGrid/Authoring/ReplayRetained.py Status.json \
  --reader-root /path/to/Kit --output /tmp/Affected.json \
  --failure-cluster RECORDED_SHA256 --previous /tmp/Replay.json
```

Repeat selectors to form a union within each selector type; feature and cluster
selectors intersect. Cluster identities come from accepted original decoder
records, not a new classification algorithm. Missing requested clusters or
features fail explicitly. `--match` retains its complete exact-receipt replay
contract and cannot be combined with selectors, limits or previous reports.

`--previous` reuses a case only when the implementation, options, source case,
accepted capture and original decoder receipts match. It validates retained
bundles, captured native measurement report artifacts and hashes even on a hit. Duplicate previous reports and overlapping
cases produce one reused case. A decoder change runs decoding again against the
retained bundle, without calling a native application. Legacy reports without the
new implementation identity safely miss once. Reports preserve each case's actual
reader and runner revision and the pinned prior report; a reused unresolved result
still returns exit 3. No bookkeeping is written into CAD files.

Replay reports separate fresh/reused counts, retained-input validation, decoding,
comparison, fingerprinting and remaining orchestration time. A zero native-capture
time means this command does not capture; it does not estimate historical capture
cost. Decode time includes the existing deterministic repeat. Comparison time
covers neutral evidence projection; the residual includes CLI startup, Git checks,
report handling and other work outside the named stages.

## Independent scopes

New catalogue plans record the existing catalogue family prerequisites as explicit
`scope_dependencies`. They no longer add an artificial chain between consecutive
recipes. A failed submission blocks only its declared descendants; other scopes
continue. The existing controller owns parking, retries, authorization, native
recovery and attempt budgets without changes. Document assembly dependencies are
unchanged. Saved plans without the new graph retain their original sequential
submission behavior on resume, preserving their accepted definitions and receipts.

## Measurements and verification

The [source-bound benchmark record](../../../../re/automation/Acceptance/SelectiveReplay/Measurements.json)
contains the raw before/after samples and source hashes. On two retained P01
sources, all three before/after reads produced the same neutral hashes. The first
SOLIDWORKS read fell from 1.870 seconds to 0.712 seconds; the first
Fusion read rose from 0.006 to 0.521 seconds because the original
public discovery had already imported Fusion during the earlier SOLIDWORKS read.
These are sequential-process import effects, not independent cold-format trials.
Warm decode times stayed approximately 0.036 seconds for SOLIDWORKS and 0.005 seconds
for Fusion. Evidence comparison took approximately 0.001 and 0.0005 seconds.

Fingerprint inventories fell from 5,019 Python files to 1,473 dependencies for
SOLIDWORKS and 3,759 for Fusion, including resources. Median fingerprint time rose
from 0.142–0.145 seconds to 0.183 and 0.349 seconds respectively. The
narrowing reduces unnecessary invalidation; it is not a measured hashing speedup.

The retained [desktop campaign](../Encoder/Desktop/CampaignSourceDecodeReuse.md)
measured 517.5–620.6 seconds of native verification versus 8.1–63.5 seconds of reader
stage time. Its cache-enabled campaign was slower overall. It provides evidence
that native work dominated that sample, not a matched result for this change.
No new native capture or end-to-end campaign speedup is claimed.

Process regressions join the existing complete-suite discovery under
`tests/Research/Inference/Replay/`. They cover committed unrelated writer changes,
relevant resource changes, duplicate replay requests, immutable native captures,
blocked and exhausted scope attempts, independent progress and repeat submission.
Execution evidence is pending remote CI at initial publication. Existing deep
assembly, missing-history, datum-only and suppressed-feature coverage remains in
the complete suite; this benchmark does not establish those boundaries or native
acceptance. Full candidate acceptance runs through the existing queue/audit workflow.

Initial ownership, native In Progress and project write access were verified. The
initial progress readback returned `graphql_rate_limit`. A later live readback
confirmed that the project item remains In Progress.

Delivery: [PR #1005](https://github.com/TryUniCAD/Kit/pull/1005), opening code head
`0445983f6a6b8ddefdbe07147bc8aa94987a8890`. Static checks and source-bound
benchmarks are recorded above. Process CI and configured review remain pending.

The bounded CI repair retains all real planning inputs while constructing a compact,
rebuilt fixture base and candidate for the existing reviewer budget process test.
The 200 KB source and 900 KB context limits, complete-source assertions and
oversized rejection remain unchanged. The live formatted planning file is no
longer assumed to fit the fixture boundary.

Repeat submission uses the same ledger and plan with a fresh receipt directory.
The [receipt directory gotcha](../../../Gotchas/Research/Controller/CatalogueSubmissionReceiptDirectory.md)
explains why the first run's files stay in place.
