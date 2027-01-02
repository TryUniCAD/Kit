# Scanner dependencies can retain vulnerable releases

The [queue OSV report](https://github.com/TryUniCAD/Kit/actions/runs/51685321278/job/159770424007)
flagged orjson 3.12.0 and wcmatch 11.2. The latest orjson release at the time, 3.13.0,
still had [no published fix](https://github.com/advisories/GHSA-x24x-6cph-g679).
The previous wcmatch fix predates [a later advisory](https://github.com/advisories/GHSA-5fhc-4v76-7q52).

Cloudsplaining 0.7.0 requires Policy Sentry 0.13.x, which imports orjson.
Semgrep 1.187.0 declares wcmatch 8.x. Updating either scanner's lock entry alone
cannot select both fixes. Inspect the inverse dependency tree and check the
[targeted overrides](../../../Changes/Ci/Security/ReviewerQueueDependencies.md).

Checkov can return an unknown result if IAM analysis raises an exception.
Verify both a bounded and an unrestricted policy through the installed scanner.
Require the exact pass and finding in the report. An exit code alone is insufficient.

On [the first integrated repair](https://github.com/TryUniCAD/Kit/commit/7f34e3114420651493e8c839a2707957a5049586),
the adaptive selector included the workflow but omitted its scanner patch and the dependency manifest.
Review the patch and manifest with the workflow. The [risk rules](../../../Changes/Review/Runtime/AdaptiveReviewDepth.md)
prioritize both paths without raising the size limit.
