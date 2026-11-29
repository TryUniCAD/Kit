# Generated views can exhaust complete source context

Expected: unchanged planning generators can supply trustworthy coverage when their generated output does not fit in review context.

Observed: PR #409 at `6d0b5ef0eaf6b7d86711422e63f6946a27efa4ac` retained partial coverage for `DependencyTiers.svg`, `Gantt.svg` and `Tasks.md` even though the two BoardData files rebuilt exactly.
Only the two BoardData paths were eligible for reconstruction, while the three remaining views consumed their before, after and target source budgets.
The current review reported no concrete blocking defect but correctly withheld approval.

The bounded repair adds those three explicit paths to the existing exact reconstruction mechanism.
It still requires a current trusted base, unchanged generator and dependencies, fully supplied changed inputs, regular Git files, and actual byte equality before and after.
Increasing source limits or attaching hashes alone cannot establish coverage.

See [behavior and verification](../../Changes/Review/GeneratedViewCoverage.md) and the [native review](https://github.com/TryUniCAD/Kit/pull/409#pullrequestreview-6103121445).
