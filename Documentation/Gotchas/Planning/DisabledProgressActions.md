# Disabled Actions blocks live progress refresh

## Expectation

An active workflow file can be dispatched after its authorized review request is recorded.

## Actual behavior

On 2026-12-09, the authorized review dispatch for PR #555 returned HTTP 422: `Actions has been disabled for this repository`.
The repository still listed its workflow files as active, so that listing did not establish execution availability.
That restriction blocked the README progress schedule and remote process verification at the time.
Later pull request checks ran; they do not prove that the progress schedule or its credential is configured.

## Workaround

If the restriction recurs, a repository administrator must restore Actions availability through the repository's normal administration process.
Do not change protection or acceptance gates to bypass the restriction.
Configure the project-read secret and run the progress workflow from main after merge.
Retain the timestamp on the last successfully published image until a fresh export succeeds.
See [PR #555](https://github.com/TryUniCAD/Kit/pull/555) and the [tracking guide](../../Planning/ReadmeProgress.md).
