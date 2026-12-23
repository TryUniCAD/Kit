# Faster CI for decoding data

Keep decoding data and corpus changes separate from code changes to use the shorter checks.
No label, command or repository setting is required.
The trusted base selects checks for each PR and again for the complete merge group.

## Eligibility

The [research policy](../../../.github/DecodingResearch.json) lists eligible paths.
Examples include JSON under `re/data/`, `re/automation/Corpus.json`, Fusion studies and SOLIDWORKS corpus files.
At least one changed path must be under an approved research directory.
Both sides of a rename must qualify.
The [selector](../../../.github/scripts/Research/SelectResearch.cjs) accepts listed text, structured data and CAD file extensions.
Binary corpus files can qualify without a textual patch.

Code, SDKs, workflows, scripts, writer paths and unknown file types retain full checks.
Generated JavaScript and HTML also retain full checks.
Empty, divergent and potentially truncated comparisons of 300 files or more cannot qualify.
An API failure or invalid policy blocks validation.
A group that includes code runs the full queue checks even if an individual PR qualified.

## Required checks

Eligible PRs skip collection, conversion, reviewer compatibility, Bandit, SBOM, Python path and CI policy preflights.
The CodeQL selector recognizes eligible data under the accepted policy.
Workflow lint, release validation, review and the other PR requirements still apply.

The queue skips product test planning, shards, platform and CLI compatibility, code analysis, dependency scans and SBOM generation.
Admission and the research job must succeed.
The job checks the diff, file types, executable flags, JSON and JSON Lines.
It runs controlled Gitleaks scans on the diff and commit range.
Pyright, Mypy and Python steering still run in both phases.

Both required checks, `CI Agg` and `Merge queue acceptance`, must pass.
The aggregate independently verifies scope and rejects reported failures.
Manual audits retain full coverage.
The change does not enroll or merge a PR, reorder the queue or change branch protection.

## Verification

[PR checks](https://github.com/TryUniCAD/Kit/actions/runs/51450827226) passed on `637926830dcac11b0cf0ffc81301eb0d1b9153dc`, including selector, artifact, aggregation and shell gate processes.
[Parallel validation](Scheduling/ParallelValidation.md) preserves the data exception when the workflow skips entire matrices.
Data-only timings and merge-group acceptance remain unverified.
