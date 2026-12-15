# README progress and repository banner

The README displays the UniCAD banner above the title alongside the live feature
progress section. The banner has alternative text naming its CAD format icons.
The progress images and linked feature lists retain the refresh and evidence
rules described in [the progress guide](../../Planning/ReadmeProgress.md).

The banner is a repository asset and does not depend on the progress workflow.
Progress refresh still requires project credentials and a successful scheduled
or manual workflow run. The displayed counts do not establish CAD acceptance.

## Verification

The combined delivery retains the source banner and progress implementation
from PRs [#558](https://github.com/TryUniCAD/Kit/pull/558) and
[#555](https://github.com/TryUniCAD/Kit/pull/555). Six existing progress
process scenarios passed on Windows, including publication to a local Git remote.
The planning generator and freshness check passed. Current revision CI and
configured review remain required.

The combined delivery also repairs the source fixtures' naming and typing and
documents the workflow's existing contents permission. Six process scenarios,
focused Mypy, Pyright, steering, and the offline workflow security audit passed
after those repairs. See the [permission comment gotcha](../../Gotchas/Ci/Audits/WorkflowPermissionComments.md).

## Delivery supersession

On 2026-12-15, source PRs 555 and 558 were closed unmerged as superseded by [PR #607](https://github.com/TryUniCAD/Kit/pull/607). Their exact tips were verified as ancestors of `2920574f00c699766bed463627e3c0bfb3451719`, which passed all 86 PR checks. Each source retains its branch and an explicit replacement link. Existing task statuses, owners, historical evidence and unfinished exits are retained; closure does not complete their scope. The configured current-head review returned no reliable verdict or approval, and native merge-group acceptance remains outstanding. The replacement and its prerequisites are now covered by the user's explicit merge request, subject to all existing gates.
