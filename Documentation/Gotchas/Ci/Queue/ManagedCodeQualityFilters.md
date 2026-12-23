# Managed Code Quality has no decoding PR filter

Expected: managed Code Quality can exclude decoding-only pull requests.
Actual: its setup API configures languages, runners and service state without
a per-PR path predicate. Disabling it affects all future managed scans.

Use the conditional workflow and trusted-base selector. Keep managed scanning
enabled until the replacement has merged and passed. Retain independent queue
security acceptance. See [the rollout](../../../../Changes/Ci/DecodingPrCodeql.md)
and [the setup API](https://docs.github.com/en/rest/code-quality/code-quality).
