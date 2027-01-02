# Information plan

## Purpose

This plan controls the maintained Kit documentation.
It applies to the product revision stored with the document set.
The [standards register](../Standards/Scope.md) identifies the applicable editions and evidence limits.

## Readers and tasks

- **Python integrator.** Use [getting started](../GettingStarted.md) to install Kit and call its API. This requires Python environment and file management skills.
- **Conversion operator.** [Convert a sample part](../Tasks/FirstConversion.md) to select formats and evaluate a result. This requires familiarity with CAD files and the intended output.
- **Adapter developer.** Use the [architecture guide](../Reference/Architecture/Overview.md) to trace reads and writes. This requires knowledge of Python contracts and the source format.
- **CAD researcher.** Follow the [research method](../Reference/Research/Methodology.md) to record format evidence. This requires experience with vendor tools and experimental controls.
- **Contributor.** Use the [contribution workflow](../Reference/Overview/Contributing.md) to submit a documented change. This requires Git and PR review skills.
- **Documentation maintainer.** Follow the [review procedure](Review.md) before publication. This requires product knowledge and technical writing skills.

No page assumes that the reader has access to a private conversation.
Each task states its files, tools, permissions, and expected result.
Examples use public API names and do not require internal implementation imports.

## Information structure

Link the principal tasks and limits from `README.md`.
Keep the following sections under `Documentation/`.

- `Tasks/` gives procedures for user outcomes. Include failure recovery.
- `Reference/` explains APIs, models, adapters and research. Link to the owning source.
- `Standards/` defines language rules, terminology and conformance scope. Keep evidence gaps visible.
- `Maintenance/` describes planning, review and delivery. Record process evidence.
- `Changes/` records behavior changes and historical verification. Preserve the event meaning and source links.
- `Gotchas/` describes unexpected behavior and workarounds. Link to the current guide.

## Responsibilities

- The change author updates affected information with the product change. Link the change entry in the PR.
- The technical reviewer compares statements with source behavior. Tie findings to a revision.
- The language reviewer checks terminology, grammar and procedure structure. Record the scope and unresolved words.
- The documentation maintainer resolves defects and controls publication. Keep the release record.
- The repository administrator authorizes queue enrollment or merge. Verify permission and record the explicit request.

One contributor can perform more than one role.
Record who performed each review.
Role definitions do not appoint a person or add a GitHub approval requirement.
The configured automated review and repository gates remain in force.

## Change control

1. Identify the changed user task.
2. Record the affected audience and product revision.
3. Update the task and reference pages together.
4. Add a separate [change entry](../Changes/Index.md) for each repository addition.
5. Update the term register when terminology changes.
6. Complete the review procedure on the proposed revision.
7. Publish only the authorized document set.

Documentation work belongs in the same PR as its product change.
For a documentation-only correction, record the incorrect statement and its replacement.
Do not retain an unsupported product claim to avoid a documentation change.

## Accessibility and localization

The maintained source language is English.
No translated edition is declared by this plan.
Use descriptive headings, ordered steps, text alternatives, and tables with clear headers.
Provide essential diagram information in prose.
Do not rely on color or images for a required instruction.

If a translation is added, retain exact identifiers and commands.
Record the source revision and language-specific reviewer.
Mark a translation as stale when its source procedure changes.
Do not publish a translation as current without a review of changed meaning.

## Maintenance triggers

The [completion roadmap](../../Roadmap.md) orders product milestones.
The [conversion backlog](ConversionBacklog.md) records task ownership, dependencies, open PRs and completion conditions.
Consult both before planning new work.
Keep detailed research status in its owning register and link it from the backlog.

Review the affected pages when an API, adapter, dependency, error, workflow, or support claim changes.
Review the standards register before each documentation release.
Record user-reported defects through the [feedback procedure](Feedback.md).
Keep unresolved defects linked to their affected pages.

## Success evidence

The review record identifies the revision, checked tasks, findings, and unresolved limitations.
CI proves only the checks it actually executes.
Publication evidence identifies the output location and source revision.
Neither record establishes full standards conformance without the complete requirement assessment.
