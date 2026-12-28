# A third-party app can interrupt Scorecard

Scorecard's GraphQL query reads check suites for recent merged pull requests.
Resolving an app in that query can trigger its owner's IP restriction.
The [queue log](https://github.com/TryUniCAD/Kit/actions/runs/51685321278/job/159770424038)
shows both CI-Tests and SAST stopping on that error.
[Upstream issue 5382](https://github.com/ossf/scorecard/issues/5382) describes the same behavior.

Use the [repository check suites endpoint](https://docs.github.com/en/rest/checks/suites#list-check-suites-for-a-git-reference)
for each requested PR head when that specific query fails.
Require the same head, unique suite IDs, app slugs, states and a complete count across pages.
Queued suites can lack a conclusion. Completed suites need one.
Discard partial GraphQL data and propagate any REST failure.
See the [queue build and verification procedure](../../../Changes/Ci/Security/ReviewerQueueDependencies.md).
