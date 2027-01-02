# Install the pinned NLTK source without a Git fetch

The development environment for Safety uses NLTK 3.10.4 from
[commit ba6b259aa9](https://github.com/nltk/nltk/commit/ba6b259aa94a85168c031ad60e4072538c30b513).
The [uv override](../../../../pyproject.toml) now downloads that commit as a
[source archive](https://docs.astral.sh/uv/concepts/projects/dependencies/#url).
The override and [lock](../../../../uv.lock) pin SHA-256 `669da33403fc851b91d10844d8f642caa9cbdd3fa985533c8ad4e02159ac200f`.
Use the existing `uv sync --frozen --all-groups --all-extras` command.
The [queue setup failure](../../../Gotchas/Ci/Dependencies/NltkGitFetchStall.md) occurred before test collection.

## Verification

All 859 files in the download matched the output of `git archive` at that commit.
The lock retained all 204 packages, versions and dependency edges, and the seven-day cooldown.
With uv 0.12.5, `uv lock --check --offline` passed and fresh frozen environments installed 203 packages each on macOS with Python 3.11.15 and 3.14.6.
Independent offline builds from Git and the archive on both interpreters used `SOURCE_DATE_EPOCH=1792449628` and `PYTHONHASHSEED=0`.
All four wheels had SHA-256 `8f4e712f741b19383905ba0be06323a29f83f3c73deb311c9a4572bfa896f33b` and the same 382 members.

Cold installs still need HTTPS access. The change leaves repository checkout, timeouts, test coverage and security checks unchanged.
Queue acceptance requires a fresh candidate.
