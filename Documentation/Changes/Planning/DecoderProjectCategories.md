# Decoder project categories

## Behavior

Split planned inventory, queued work, active decoding, blocked work, verification, review, parent tracking, triage, cancellation and completion.
Historical active claims require triage instead of remaining permanently In Progress.
Project imports use the same category rules.

The catalogue decoder observes its plan, receipts and controller states during execution and resume.
It publishes workflow states automatically through the existing authenticated GitHub CLI.
Completed decoder jobs select Verification, retaining broader feature and native acceptance requirements.
Failed publication preserves a local pending observation and does not stop independent decoding.

## Usage

Follow the [decoder category guide](../../Planning/DecoderStatuses.md) for migration, credentials, offline operation and publication retry.
The migration keeps completed cards and native assignees.
It preserves option identities and checks live item timestamps before each update.

## Limits

The observer reports research workflow states, not full CAD qualification.
It preserves completed cards and does not transfer ownership or start agents.
Historical claims need an owner to supply fresh evidence after triage.
Publication requires project access and the imported stable scope IDs.
An older running decoder must use the changed checkout on its next invocation or resume.

## Verification

The [live migration record](../../../re/automation/Acceptance/ProjectDecoderStatuses/LiveMigration.json) records category readback and preserved ownership.
CLI help, planning regeneration, generated freshness and whitespace checks passed locally.
The shared complete suite includes `tests/Research/Planning/DecoderStatusFlowTests.py`.
This process flow invokes the real catalogue runner, retains failed publication, and reads the saved observation through the retry command.
Remote CI, configured review and merge-group acceptance remain separate gates.
Process tests have not run locally under repository execution policy.
GitHub rejected the authorized review workflow dispatch with HTTP 422 because Actions is disabled for this repository.
The current head had no Actions runs at inspection.
An administrator must restore Actions availability before required CI and configured review can execute.
No repository settings or acceptance gates were changed.
