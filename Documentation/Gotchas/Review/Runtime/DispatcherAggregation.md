# The aggregation fixture expects every pull request workflow

Adding a `pull_request_target` workflow for automated review might seem to leave CI aggregation untouched, because repository policy keeps review out of the CI allowlist.
`tests/Policy/CiAggregation/ExpectedChecks.cjs` instead expected a report for every pull-request-triggered job.
After PR #402 added `ReviewRequest.yml`, the reviewer aggregation and CI report tests failed with `CI jobs missing from the aggregate: Dispatch protected account review`.
Merge-group candidates reused earlier passing results, so only full audits exposed it.

Name every reviewer workflow in `.agents/skills/standard-pr-practice/ReviewBot.json`; the request dispatcher is `AccountReview.RequestWorkflow`.
The fixture still supplies those workflows' runs and jobs to the aggregator, failing, and excludes them only from the expected aggregate. It asserts that CI still passes and that none of them is reported.
Do not add review workflows to the CI allowlist.
See [the repair](../../../Changes/Review/Runtime/ReviewScriptCodeqlAggregation.md).
