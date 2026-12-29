# Large pull requests report old CodeQL findings

## Expectation

CodeQL on a pull request reports findings on the lines that the pull request changes.

## Observed behavior

GitHub returns at most 300 changed files for a comparison. Above that, the CodeQL action warns `Cannot retrieve the full diff because there are too many (300) changed files` and reports findings for the whole repository. PR #612 changed 552 files and no C#, yet its C# job reported 584 blocking findings, all in files identical to `main`.

Changing the base branch does not start a new scan. A run that began before the change still compares with the old base, and rerunning it repeats that comparison.

## Workaround

Keep each pull request below 300 changed files. For stacked parts, set the new base first and push afterwards, so that the scan starts with the right comparison. Check the job annotations for the warning before treating reported findings as new. Do not suppress findings or change the queries.

See the related [research comparison limit](../Research/ResearchComparisonLimit.md).
