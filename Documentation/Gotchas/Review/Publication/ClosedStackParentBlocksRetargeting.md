# A closed stack parent can block retargeting

Closing [#516](https://github.com/TryUniCAD/Kit/pull/516) left [#508](https://github.com/TryUniCAD/Kit/pull/508) in GitHub stack 519.
Changing its base directly returned HTTP 422 even though the parent was closed.

Check stack membership and queue state before changing a base.
Stack 519 contained only the closed parent and #508. Neither was queued.
Removing that obsolete association through the [stack API](https://docs.github.com/en/rest/pulls/stacks#remove-pull-requests-from-a-pull-request-stack) preserved the PRs and branches.
GitHub then accepted main as the base for #508.
Verify the target and compare the resulting tree with main to exclude changes from the closed parent.
