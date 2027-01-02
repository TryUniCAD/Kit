# Assess completion on queue drain

AUTO-10 belongs to Codex after #1053 and #1044. Add an assessment object
to the trusted supervisor gap_progress settings alongside config and sha256.
Set manifest to the absolute whole-part or part-set manifest path, owner_sha256
to its independently retained digest and revision to the reviewed reader commit.
Never derive either pin from the submitted bundle.

After a successful idle wake with no queued, blocked or running work the
supervisor calls PipelineStatus with the current controller and these pins.
Read CompletionAssessment.json through the current supervisor worker entry
and verify its assessment_sha256. A complete verdict applies only to that
snapshot. A failure, stale intake, missing evidence or a 30-second timeout
holds the worker. The next idle pass reassesses it. Omit assessment to leave
automatic acceptance disabled.

Source review followed the existing controller freshness checks, exit codes
and report publication. No live assessment or local tests ran.
