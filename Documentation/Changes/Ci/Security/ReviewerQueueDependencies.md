# Restore the reviewer change's queue scans

The [approved reviewer revision](https://github.com/TryUniCAD/Kit/pull/765#pullrequestreview-6501952954)
failed queue acceptance on `d8995735906ef2ea357c61368df271844a8f360d`.
The [dependency scan](https://github.com/TryUniCAD/Kit/actions/runs/51685321278/job/159770424007)
reported five advisories. [Scorecard](https://github.com/TryUniCAD/Kit/actions/runs/51685321278/job/159770424038)
could not read the app metadata for its CI and SAST checks.

## Development dependencies

The [uv overrides](../../../../pyproject.toml) select wcmatch 13.x for Semgrep.
Checkov's Cloudsplaining dependency uses the
[vendored Policy Sentry fork](../../Dependencies/PolicySentryBackport.md), which reads IAM data
with a strict standard-library decoder. It replaces the Policy Sentry 0.17.0 override
that this change first used, because one environment cannot install both versions.
The [lock](../../../../uv.lock) removes orjson and resolves wcmatch 13.0.1 with bracex 3.3.
The seven-day release delay and the runtime dependencies stay in place.

The wcmatch override exceeds Semgrep's declared range. When updating the lock,
run the existing Semgrep path check and the Checkov IAM fixture in the
[queue workflow](../../../../.github/workflows/MergeQueue.yml). Keep the repository scans enabled.
Remove the override or the fork when its parent accepts a compatible fixed release.
See [scanner dependency constraints](../../../Gotchas/Ci/Security/ScannerDependencyConstraints.md).

## Scorecard

The workflow builds OpenSSF Scorecard [5.7.0](https://github.com/ossf/scorecard/releases/tag/v5.7.0)
from its pinned commit with Go 1.27.4 and a [checksum-verified patch](../../../../.github/config/ScorecardCheckSuites.patch).
The patch handles [upstream issue 5382](https://github.com/ossf/scorecard/issues/5382).
The job reads check suites on the same repository and commit through REST when a third-party
app's IP restriction prevents the GraphQL query. It requires read access to checks.
Incomplete pages and REST errors fail the scan.

The repository scan must include CI-Tests and SAST. The candidate report must match the queue commit.
Keep both reports and the normal history depth. Remove the patch after verifying an upstream release
against the [restricted app case](../../../Gotchas/Ci/Security/ScorecardSuiteMetadata.md).

## Verification

With the original 0.17.0 override, pinned uv 0.12.5 verified the 205-package lock. A frozen Python 3.11.15 environment ran
Checkov 3.4.11 on two temporary Terraform policy documents. CKV_AWS_111 passed the single-object
write and flagged the unrestricted write with no parsing errors. Semgrep 1.187.0 passed both
the command-line and rule-level include and exclude checks.

Go 1.27.4 built the patched CLI from `d7552fb3cdc05e9f6426177d3328887304fce554`.
The patched repository client passed 12 scenarios against a temporary TLS service.
Normal GraphQL used no REST calls. Two-page responses preserved completed, queued and failed suites.
Truncation, duplicates, a changed count, a wrong revision, missing app or conclusion data,
REST denial and unrelated GraphQL errors all returned errors.

These are isolated compatibility results. The native queue must run the full scans on a new candidate.
