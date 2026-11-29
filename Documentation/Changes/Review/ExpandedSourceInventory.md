# Review up to eighty changed sources

The source collector now considers eighty changed files instead of forty.
This permits bounded reviews of deliveries such as PR #415 without dropping files solely at the old count limit.
The 900,000-byte encoded context and 160,000-byte individual snapshot limits remain enforced.
Binary refusals, exact generated reconstruction and honest incomplete-coverage reporting remain unchanged.
A request beyond eighty files remains incomplete and cannot receive automatic approval.

A real Git and production collector scenario verifies all before, proposed and target snapshots for forty-eight changed files.
The count-boundary scenario now verifies eighty selected files and one explicitly unselected file from an eighty-one-file delivery.
Both run through the existing shared merge-queue suite.
All twelve real Git and production collector scenarios passed locally in 29.56 seconds.
Steering, Mypy and scoped Pyright passed for the affected implementation and process cases.
Current-head remote CI, configured approval and deployment remain pending.
