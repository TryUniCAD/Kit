# Clear latent review-script CodeQL findings and the review aggregation fixture

Full merge-queue audits of `main` at `2a11680d` failed two gates that merge-group candidates did not show.

## Python CodeQL

`Analyze python` reported 22 findings in `.github/scripts/Review/**`: 21 `py/path-injection` and one `py/command-line-injection`.
The repository configuration uses `threat-models: local`, so runner environment variables and command-line arguments are untrusted sources.

- The new `TrustedPath` helper resolves each runner-supplied file location with `realpath`. It accepts the location only inside two roots that no environment variable controls: the checkout containing the script, and the runner work folder `_temp` directory beside it (`<work>/<repo>/<repo>` and `<work>/_temp`).
  If `RUNNER_TEMP` is set and disagrees with that layout, the helper fails closed instead of trusting it.
  Event, output, report and context paths pass through it, and the account credential directory now comes from the trusted temporary root directly.
- The new `ApiRoute` validator requires every `gh api` route to fully match a strict grammar.
  Routes must start with `repos/`, `orgs/`, `apps/` or `users/`, and contain only literal path segments and simple query pairs, with no traversal.
  Each path segment is percent-decoded and rejected if it is empty, `.`, `..`, or contains `/`, `\`, `?`, `#`, `%` or a control character. Each decoded query pair is rejected if it contains `#`, `\` or a control character. Encoded traversal (`%2e%2e`), encoded separators (`%2f`) and double encoding therefore cannot pass.
  It replaces the former prefix check in `ApiCall` and is registered as a command-injection barrier in `.github/CodeQL/extensions/KitPython/PythonModels.yml`, like the existing `convert.Security` validators.
  `tests/Policy/CodeqlPolicyTests.py` records it in the reviewed barrier inventory.

No query, filter, threat model or suppression changed.

## Aggregation fixture

`tests/Policy/ReviewerAggregationTests.py` and `tests/Policy/CiReportsTests.py` failed with `CI jobs missing from the aggregate: Dispatch protected account review`.
PR #402 added `ReviewRequest.yml`, whose `pull_request_target` job is the account reviewer's request dispatcher.
CI aggregation deliberately excludes automated review, so `CiReports.cjs` never reports it.
The test fixture, however, expected every pull-request-triggered workflow.
The reviewer registry now names the dispatcher as `AccountReview.RequestWorkflow`.
The fixture still feeds every registry reviewer workflow run and job into the aggregator, as GitHub returns them, but with a `failure` conclusion. It excludes them only from the expected aggregate.
The harness asserts that CI still passes and that no review job URL is reported, so a regression that lets the dispatcher affect CI health fails the suite.
CI aggregation itself is unchanged.

## Verification

- [Audit run 46210048376](https://github.com/TryUniCAD/Kit/actions/runs/46210048376) on `ed73abc` passed `Analyze python` ("CodeQL reported no findings") and the complete test suite. Later commits add only tests and this entry, and each later head needs its own audit.
- Local CodeQL CLI 2.27.6 with `--threat-model=local`, both repository Python suites and the repository model pack, run on the review scripts at `ed73abc`: 22 findings before, none after.
  The remaining local `py/possible-timing-attack-against-hash` result is excluded by repository configuration.
  The earlier local `py/command-line-injection` result at `Runtime/RunProcess.py:9`, which CI did not report, is also gone because the credential directory no longer comes from an environment variable.
- The new process-level `tests/Policy/Review/BoundaryTests.py` runs the real `Admit.py` with output paths inside the checkout, outside it, through traversal, through a symlink escape and with `RUNNER_TEMP=/`. Only the inside path is accepted, and nothing is written outside. It also runs the real `PollMentions.py` with a recording `gh` program on `PATH`: a valid repository reaches `gh` with the exact route, while option-like, traversal, encoded-traversal (`%2e%2e`) and encoded-separator (`%2f`) repository names are rejected before `gh` runs.
- The CodeQL policy, reviewer aggregation, CI report, account review, mention admission, generated coverage and boundary tests pass locally. The two aggregation modules failed on `main` before this change.
- The new `tests/Policy/Review/LayoutTests.py` rebuilds the GitHub runner layout (`<work>/Kit/Kit` and `<work>/_temp`) from the real sources. It runs the real `Admit.py`, `RunModel.py`, `Validate.py` and `SaveAuth.py` processes in workflow order, with recording `docker` and `gh` programs and the runner's event and file-command paths. It checks the output, the `0600` credential file under `_temp/ReviewAuth`, the exact `/auth` bind mount, the report validation, secret persistence through `gh secret set` and credential deletion. It also checks that a mismatched `RUNNER_TEMP` fails closed. A protected hosted review still runs only from the default branch after merge, so it is not claimed here.
- The new repository policy check `tests/Policy/Review/RouteInventoryTests.py` parses every `ApiCall` and `ReadPages` call site under `.github/scripts/Review/` (30 sites, with pagination suffixes and named reaction routes resolved). It renders each with representative values and sends it through the production `ApiCall` in a separate interpreter, with a recording `gh` on `PATH`. Every production route reaches `gh` as exactly `api <route> --hostname github.com`, and option-like and encoded-traversal routes are refused before any `gh` process starts.
  The same module checks that every `actions/checkout` step in `AccountReview.yml` uses the default path and that no step sets `working-directory`, which is the layout `TrustedPath` derives its roots from.

See [Python path barriers](../../Gotchas/Review/PythonPathBarrier.md) and [review dispatcher aggregation](../../Gotchas/Review/DispatcherAggregation.md).
