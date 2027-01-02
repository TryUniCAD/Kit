# Count verified original gaps once

AUTO-07 belongs to Codex after #1051. Supply the original queue ranking
and final ranking in the [part set evidence](PartSetEvidence.md). Each ranked
cause identifies one gap regardless of job, retry, repeated feature or source
count. Every affected original must close that cause. Ambiguous identities
or conflicting source rosters block the assessment.

Read verified_closures.by_gap for the affected original hashes. The controller
publishes original_gaps_closed only after the current evidence and intake
pass. Replay candidates and completed investigations are separate.
Source review traced ranking grouping, per-part comparison and the final
controller gate. No local tests or independent native assessment ran.
