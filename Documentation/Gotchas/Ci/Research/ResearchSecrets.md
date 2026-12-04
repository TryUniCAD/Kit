# Research paths and secret scans

The full Gitleaks history job uses `.github/config/Gitleaks.toml`.
That policy explicitly excludes `re/`, so retaining that job alone does not scan research files.

The lightweight research job instead scans the candidate diff through the pinned CLI's stdin command.
Its separate configuration extends upstream rules without the research-path exclusion.
Positive and negative controls must pass before the candidate diff is checked, and output is redacted.
The product history job keeps its existing policy and scope.
See [the research queue policy](../../../Changes/Ci/DecodingResearchQueue.md) and [the upstream command contract](https://github.com/gitleaks/gitleaks#commands).
