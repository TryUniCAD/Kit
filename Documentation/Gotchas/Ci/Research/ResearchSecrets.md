# Research paths and secret scans

The full Gitleaks history job uses `.github/config/Gitleaks.toml`.
That policy explicitly excludes `re/`, so retaining that job alone does not scan research files.

The lightweight research job instead scans the candidate diff through the pinned CLI's stdin command.
Its separate configuration extends upstream rules without the research-path exclusion.
Positive and negative controls must pass before the candidate diff is checked, and output is redacted.
The product history job keeps its existing policy and scope.
See [the research queue policy](../../../Changes/Ci/DecodingResearchQueue.md) and [the upstream command contract](https://github.com/gitleaks/gitleaks#commands).

The upstream default policy excludes alphabet-sequence token placeholders.
A positive control made from the alphabet therefore passes without detection.
Generate a deterministic synthetic token body from a fixed public phrase hash
instead, and require exit 23 with redacted output. The control is not a credential.

A clean net diff does not prove a clean commit range. Scan the candidate history
with `gitleaks git --log-opts=BASE..HEAD` in addition to the final diff. Older manual
audits may lack the workflow revision in local objects; retrieve the immutable
control configuration through the authenticated repository API.
