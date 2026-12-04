# Decoding research queue

Decoding research and evidence chores can use a small merge-queue check set.
The policy is the explicit path allowlist in `.github/DecodingResearch.json`.
New experiments can use `re/Decoding/`; existing listed decoder studies and research documentation also qualify.
Planning records and generated views can accompany the research.
Production sources, CLI code, dependencies, tests, workflows, writer studies and unlisted paths retain full acceptance.

## Selection

The classifier reads the policy from the exact merge-group base commit.
It compares that base with the complete candidate, including other queued changes.
Every current and previous rename path must be allowed.
An absent policy, empty comparison, nonancestor base, mismatched candidate or comparison with 300 or more files selects full acceptance.
API failures and malformed policies fail validation.
GitHub exposes at most 300 files in a [comparison response](https://docs.github.com/en/rest/commits/commits#compare-two-commits).

No title or label enables the path.
Changes to the classifier or allowlist require normal CI themselves.
The rollout PR runs full acceptance because its trusted base has no research policy.
Manual source audits also retain full acceptance.

## Queue checks

Eligible candidates run trusted classification, `git diff --check`, Python syntax checks using Python 3.14, JSON and JSONL parsing, and a check for symbolic links and executable artifacts.
Changed research programs are inspected without execution.
`Merge queue acceptance` requires classification and research checks to pass and the product jobs to be explicitly skipped.
`CI Agg` independently classifies the exact candidate and accepts only the corresponding skips; reported failures remain blocking.

Full test planning and execution, platform compatibility, product type and steering analysis, codec qualification, deep security analysis and SBOM jobs do not run on eligible candidates.
PR checks and configured current-head review remain unchanged.
The path removes those queue workloads; hosted scheduling and native queue batching can still add latency.
It does not change repository protections, authorize queue enrollment, or claim decoding correctness, conversion support or native CAD acceptance.
The owning research task must retain its deterministic decode receipts and unresolved evidence.
The executable check does not inspect compressed archives for vendor software; the research artifact policy remains applicable.

## Verification

Process checks cover the real phase selector and aggregate, eligible and mixed changes, renamed production sources, writer and planning-code exclusions, large and empty comparisons, missing and malformed policies, denied API access, ancestor mismatch, research gate failures, skipped required gates and reported scanner failures.
They execute through the existing CI policy preflight and complete queue suite.
At implementation, planning generation and freshness checks passed locally.
At `09871c003cd6f628e6aa73815d4408c4866d8599`, the remote policy job passed 633 of 634 process checks, including all eight artifact inspection cases and all eight research gate shell cases.
The remaining aggregate case exposed missing permission for skipped dynamic shard names; the repair limits pattern-based skips to independently classified research candidates.
Reviewer compatibility passed 74 of 75 cases; compact fixture JSON repairs the existing generated-context boundary without changing snapshot limits or assertions.
See [planning snapshot formatting](../../Gotchas/Ci/Testing/PlanningSnapshotFormatting.md).
Current-head PR CI, configured approval and native merge-group acceptance remain pending.
No live speed measurement or successful research-only queue candidate is claimed.
