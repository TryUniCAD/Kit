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
