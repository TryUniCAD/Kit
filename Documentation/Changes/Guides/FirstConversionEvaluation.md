# Verify the first conversion and recovery guides

## Behavior and use

Follow [the CLI exercise](../../Tasks/FirstConversion.md) or [the Python procedure](../../Tasks/ConvertDocument.md) with the supplied Kit cuboid.
The CLI now distinguishes a saved model, its printed report and a separate inspection report in help.
If the inspection destination exists, the diagnostic identifies that path and recommends a new `-o FILE`.
A JSON reader type error retains the original reason and explains how to recover if the input was an inspection report.
The exit codes, strict reading, measurement requirements and default overwrite protection are unchanged.

[Format selection](../../Tasks/SelectFormat.md) checks each direction.
[Result evaluation](../../Tasks/InspectResult.md) distinguishes terminal fields from the two Python result types.
[Recovery](../../Tasks/Troubleshoot.md) starts with the failing operation.
The [CLI reference](../../Tasks/CommandLine.md#decode-and-round-trip-a-basic-fusion-cuboid) removes two unmeasured Fusion writes from the first-use path.

## Installed workflow

On 30 December 2026, the author evaluated [product revision `6a4bdc6435`](https://github.com/TryUniCAD/Kit/commit/6a4bdc643556bae4462dc7558ef0c9dec09db376) on macOS.
The two isolated `uv` tool installations used CPython 3.14.6 and 3.11.15.
The commands ran outside the checkout in a directory containing spaces.

- Kit 0.1.0 reported the `f3d` reader alias and `interchange.json` writer. Python 3.11.15 refused geometry validation before writing.
- With Python 3.14.6, the [100,168-byte input](../../../re/Fusion/WriterMeasurement/edited.f3d) produced 9,828,383 bytes of Kit JSON.
  The report listed nine native transfers, no drops and no external requirements.
- The neutral inspection document equaled the saved model. The recorded source digest matched the input. The `kitHeight` value was 22.6 mm.
- Repeating conversion and inspection returned `FileExistsError` with status `1`. The source and both results retained their original hashes.
  Both new destinations matched their respective originals byte for byte.
- Strict and partial inspection reports failed as conversion inputs with `TypeError`. Neither attempt published a model.
  The [25 mm example](../../Examples/FirstUse.py) reopened successfully and still failed CLI conversion with `MissingFeatureHistory`.
- The Python conversion and separate read/write path produced the same model bytes. The SDK read one body.
  A text stream received 9,828,383 characters.

The observed model SHA-256 was `a9e8da293035c8cd3f6801d7c4a2d5d86462de7394ef0f06f210abe69a5fe4c4`.
Use the report's own count for a new run. These observations cover model export and inspection only.
No new native file, vendor application session or release qualification is claimed.

The complete candidate suite includes [installed conversion](../../../tests/Convert/Runtime/FirstModelTests.py),
[inspection retry](../../../tests/Convert/Commands/Discovery/DecodeRetryTests.py) and [partial-report rejection](../../../tests/Convert/Commands/CliSafetyTests.py).
The local task exercise is separate from those CI results.
[PR #970](https://github.com/TryUniCAD/Kit/pull/970) records the checked revisions, configured review and candidate status.

The trusted main generator reproduced all 19 planning views byte for byte before and after the opening change.
The [opening head](https://github.com/TryUniCAD/Kit/commit/b9553a3fd56bc9a51509ab8e9ebf60365ca8b6da) used the updated register, task links and PR inventory.
The other 18 generator files and dependencies matched the base, including three board assets.

## Review and CI repair

[The first scoped approval](https://github.com/TryUniCAD/Kit/pull/970#pullrequestreview-6565172141) applied to `09f047238bb745f20f0b33c605608fe0284a098a`.
It reported 5/5 and no blocking findings. It cannot approve a later revision.

- [Pyright](https://github.com/TryUniCAD/Kit/actions/runs/52820527232/job/163504819509) rejected two implicit joins. The CLI now joins the same diagnostic text explicitly.
- [Python steering](https://github.com/TryUniCAD/Kit/actions/runs/52820527200/job/163504818873) identified a 41-line test declaration.
  The [model inspection](../../../tests/Convert/Runtime/VerifyModel.py) now checks the saved bytes separately before retry.
- [Reviewer compatibility](https://github.com/TryUniCAD/Kit/actions/runs/52820527327/job/163504979041) rejected a 201,408-byte planning input.
  The two task summaries now link to the complete register. The [200,000-byte reader limit](../../Gotchas/Review/Inputs/PlanningInputSizeLimit.md) and completeness checks remain unchanged.

On [the repaired product revision](https://github.com/TryUniCAD/Kit/commit/22627f3a7a05c3a7911d182b8d7128aa2b62a36e), the installed CLI repeated the 22.6 mm inspection and both safe retries.
The model and report matched their earlier bytes. Both report inputs and the Python 3.11.15 geometry request still failed before publication.

## Rendered review

The author compared [the original pages](https://github.com/TryUniCAD/Kit/tree/207bb542e8fe79c9f66c5ed56ad8907f68bf7a31) with [guide revision `ccddac5ebe`](https://github.com/TryUniCAD/Kit/tree/ccddac5ebebf5b54131dc78d0e5157baa5831bfa).
The review covered the README, documentation index, getting started and eight task guides.
It also covered the information plan, review, feedback, observation procedure and three command gotchas.

The local renderer used Marked 15.0.12 with GitHub-flavored Markdown and github-markdown-css 5.8.1 in light mode.
Each page used an English document, a main landmark and the browser's default body margin.
Chromium 156.0.8078.4 ran offline at 320 × 800 and 1280 × 800 CSS pixels.
Playwright Core 1.58.2 sent Tab through the links in document order. The README disclosure was expanded with Enter.
The review checked visible focus, headings, table alignment, local paths and Markdown fragments.
The accessibility scan used axe-core 4.10.3 with WCAG A and AA tags through 2.2.

On the 13 original pages, the scan flagged 45 scrolling regions at the narrow width and one at the wider width.
Long commands now wrap in text. Shorter examples, narrower tables and lists keep related instructions together.
Across all 18 revised pages, 280 links received visible keyboard focus in order at each width.
No page, code block or table overflowed horizontally. The selected scan reported no violations or incomplete checks.
The review found no broken local target or heading-order gap. Required instructions remain available without images.

[The 5/5 review](https://github.com/TryUniCAD/Kit/pull/970#pullrequestreview-6565260841) covered selected changes at `e128f1f5a4df1bf4eb1a70ea68f3fdd945563f84`.
After [PR #968](https://github.com/TryUniCAD/Kit/pull/968) merged, the [integrated format guide](https://github.com/TryUniCAD/Kit/blob/54ae7e65b1269dc1733e44e66287baf666a80651/Documentation/Tasks/SelectFormat.md) retained the version and direction checks.
At that revision all 282 links across the 18 pages passed the keyboard and target checks at both widths.
The scan found no horizontal overflow, violations or incomplete checks. Product and test files matched `22627f3a7a05c3a7911d182b8d7128aa2b62a36e`.

These local renders do not verify GitHub's hosted layout, assistive technology or complete standards conformance.
The language review used the project [writing rules](../../Standards/WritingRules.md) and [terminology](../../Standards/Terminology.md).
Complete ASD dictionary and ISO requirement checks remain unavailable.

## Queue conflict

[PR checks](https://github.com/TryUniCAD/Kit/actions/runs/52823728738/job/163515759410) and [scoped approval](https://github.com/TryUniCAD/Kit/pull/970#pullrequestreview-6565360169) covered `2de663fe06a69a54cea5dba3dee0a7c7f79bbb44`.
The queue admitted this revision at 19:38 UTC on 2026-12-30. It conflicted with [PR #969](https://github.com/TryUniCAD/Kit/pull/969), which merged at `1bc10a1d1659dae3dc9984f2225153db6ee291ca`.
No merge-group candidate was accepted for #970 in that attempt.

Integration retained all 110 scope links and 119 existing tasks from main. The two first-use tasks keep their tested revisions.
Compact JSON formatting keeps the [planning input](../../Planning/Links.json) below its [review limit](../../Gotchas/Review/Inputs/PlanningInputSizeLimit.md).
The CLI, its conversion tests and the 18 rendered pages were unchanged by this integration.

## Queue acceptance

[PR #970](https://github.com/TryUniCAD/Kit/pull/970) merged into main on 2026-12-30 as [commit e862a22a00](https://github.com/TryUniCAD/Kit/commit/e862a22a00e3ad46b13ddb8ce0d442c33937195e).
[PR CI](https://github.com/TryUniCAD/Kit/actions/runs/52828049907/job/163530404455) and the [5/5 scoped review](https://github.com/TryUniCAD/Kit/pull/970#pullrequestreview-6565630924) covered `0803b0d15234433d50272e7dc7c80a5186470d9c`.
The merged tree matched that revision. The trusted generator reproduced all 19 planning views on both sides of the change.

The [Windows assembly check](https://github.com/TryUniCAD/Kit/actions/runs/52829336420/job/163534811249) exceeded 300 seconds on candidate `8d7f0a8e763211c27530ecb1170e638148e6d437`.
With the same files and limit, [the retry](https://github.com/TryUniCAD/Kit/actions/runs/52831451449/job/163542046466) finished that case in 265.07 seconds. All 36 cases in the shard passed.
The [suite report](https://github.com/TryUniCAD/Kit/actions/runs/52831451549/job/163545425567) recorded 10,480 passes, 426 skips and 133 reused results.
[Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52831451549/job/163549759964) and [aggregate CI](https://github.com/TryUniCAD/Kit/actions/runs/52831451553/job/163541959359) passed on the merged commit.

## Outstanding evaluation

No participants or existing observation notes were available.
Use the [private observation procedure](../../Maintenance/FirstUseEvaluation.md) with conversion operators and Python integrators.
Keep the [B10](../../Maintenance/ConversionBacklog.md#b10-firstconversion) and [B11](../../Maintenance/ConversionBacklog.md#b11-guideevaluation) parent exits open pending those findings.
