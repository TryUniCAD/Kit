# Clear latent review-script CodeQL findings and the review aggregation fixture

Full merge-queue audits of `main` at `2a11680d` failed two gates that merge-group candidates did not show.

## Python CodeQL

`Analyze python` reported 22 findings in `.github/scripts/Review/**`: 21 `py/path-injection` and one `py/command-line-injection`.
The repository configuration uses `threat-models: local`, so runner environment variables and command-line arguments are untrusted sources.

- The new `TrustedPath` helper resolves each runner-supplied file location with `realpath`.
  It accepts the location only inside the job temporary root (`RUNNER_TEMP`), the system temporary root or the checkout, and raises otherwise.
  Event, output, report, context and account-credential paths now pass through it.
- The new `ApiRoute` validator requires every `gh api` route to fully match a strict grammar.
  Routes must start with `repos/`, `orgs/`, `apps/` or `users/`, and contain only literal path segments and simple query pairs, with no traversal.
  It replaces the former prefix check in `ApiCall` and is registered as a command-injection barrier in `.github/CodeQL/extensions/KitPython/PythonModels.yml`, like the existing `convert.Security` validators.
  `tests/Policy/CodeqlPolicyTests.py` records it in the reviewed barrier inventory.

No query, filter, threat model or suppression changed.

## Aggregation fixture

`tests/Policy/ReviewerAggregationTests.py` and `tests/Policy/CiReportsTests.py` failed with `CI jobs missing from the aggregate: Dispatch protected account review`.
PR #402 added `ReviewRequest.yml`, whose `pull_request_target` job is the account reviewer's request dispatcher.
CI aggregation deliberately excludes automated review, so `CiReports.cjs` never reports it.
The test fixture, however, expected every pull-request-triggered workflow.
The reviewer registry now names the dispatcher as `AccountReview.RequestWorkflow`.
The fixture excludes the registry's reviewer workflows in the same way it already excludes the aggregate workflow.
CI aggregation itself is unchanged.

## Verification

- CodeQL CLI 2.27.6 with `--threat-model=local`, both repository Python suites and the repository model pack, run on the review scripts: 22 findings before, none after.
  The remaining local `py/possible-timing-attack-against-hash` result is excluded by repository configuration.
  A `py/command-line-injection` result at `Runtime/RunProcess.py:9`, which the CI audit does not report, is covered by PR #411's docker-flag change area and is not changed here.
- The CodeQL policy, reviewer aggregation, CI report, queue aggregation, account review, mention admission and generated coverage tests pass locally (499 tests). The two aggregation modules failed on `main` before this change.
- A merge-queue audit run on the PR head provides the revision-bound result recorded in the PR.

See [Python path barriers](../../Gotchas/Review/PythonPathBarrier.md) and [review dispatcher aggregation](../../Gotchas/Review/DispatcherAggregation.md).
