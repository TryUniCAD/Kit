# Keep interchange planning inputs within review limits

Two SOLIDWORKS queue candidates [exceeded the combined review budget](../../Gotchas/Ci/Testing/PlanningReviewCombinedInputs.md) as the task register and delivery inventory grew. More interchange work needs room for revision and acceptance evidence.

The [planning builder](../../../re/automation/Planning/Build.py) now reads the ordered `ScopeLinks` and `ExtraTasks` arrays in [Links.json](../../Planning/Links.json) followed by [SupplementalLinks.json](../../Planning/SupplementalLinks.json). Both files are required and both hashes appear in the generated manifest. The same dependency, evidence and duplicate checks apply to the combined records. Repeated JSON fields, additional sections in the second file and missing or empty supplemental arrays stop generation.

## Usage

Search both files for existing tasks. Edit each record in place. Add new tasks and scope links to the primary input. Keep the revision, schedule, dependencies, policy fields and `PlanningViews` task there. The board displays the complete schedule and [exports only the primary file](../../Gotchas/Research/Planning/BoardExportRepeatsSupplementalRecords.md). Review the exported changes before applying them.

```sh
uv run --locked python re/automation/Planning/Build.py
uv run --locked python re/automation/Planning/Build.py --check
```

All existing CI, source size and review limits remain in effect. Supplemental changes follow normal candidate validation. A change to the generator itself cannot establish trusted reconstruction with the old generator. No CAD acceptance follows from planning freshness.

## Evidence

At [the split](https://github.com/TryUniCAD/Kit/commit/73b069d58828a4712283dacd2a089ac62748e7e2), joining the two inputs restored every parsed field in order from [the original claim revision](https://github.com/TryUniCAD/Kit/commit/360fb0682aa1f86e89627aa75f59b0d58ce13fd2). The original 189,199 bytes became 113,175 primary and 76,071 supplemental bytes. The two arrays retained all 130 task records and 124 links.

The planning build and freshness check passed. Every generated file compared byte for byte with the original except the input hashes in the manifest and the primary schedule export object in the two board data files. Those three changes matched the new inputs exactly. All 5,463 board items stayed identical. This comparison precedes the delivery registration and any subsequent parent integrations. The accepted queue run and remote process checks are recorded below.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/1012#pullrequestreview-6586715244) covered excerpts at `6040e354952ce9a1dab49401904e756537ce085d`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53218618147) passed at `169793e7594e2d59b48bb6d5d7cc880056945a28`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/169793e7594e2d59b48bb6d5d7cc880056945a28) is `169793e7594e2d59b48bb6d5d7cc880056945a28`.

Planning inputs only. All 18 selected Linux cases passed, including duplicate detection, both review budgets and the previously timed-out coordination process. No new native session or catalogue qualification.

Linux call records for this scope (18 passed) · [TestReport-2](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18433556545) · [TestReport-5](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18433340942) · [TestReport-12](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18432299478) · [TestReport-16](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18432522977) · [TestReport-21](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18432533908) · [TestReport-23](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18433800403) · [TestReport-24](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18433231223) · [TestReport-25](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18432328392) · [TestReport-27](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18432932086) · [TestReport-28](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18433376390) · [TestReport-29](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18432699316) · [TestReport-33](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18432797287) · [TestReport-44](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18431944168) · [TestReport-45](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18433665217) · [TestReport-46](https://github.com/TryUniCAD/Kit/actions/runs/53218618147/artifacts/18432533942)
