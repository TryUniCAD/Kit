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

The planning build and freshness check passed. Every generated file compared byte for byte with the original except the input hashes in the manifest and the primary schedule export object in the two board data files. Those three changes matched the new inputs exactly. All 5,463 board items stayed identical. This comparison precedes the delivery registration and any subsequent parent integrations. Remote process checks and queue acceptance are pending.
