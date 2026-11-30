# Sanitized review execution diagnostics

The review runtime now requests the pinned Codex CLI JSON event stream.
It writes `ReviewOutput/Diagnostics.json` and uploads that file with the existing one-day coverage artifact, including failed executions.

The artifact contains fixed event counters, turn usage, completed MCP call counts, process outcome, report-file availability and recorded source-delivery counts.
The source summary checks the immutable manifest digest and ledger ranges. It does not establish semantic review or approval.
A successful process with a completed turn and an incomplete report can now be distinguished from an emitted failed turn or process timeout.
The event contract does not expose every service termination reason. These counters cannot prove why the model stopped.

Unknown event names, source contents, messages, arguments, tool results, identifiers, credentials and stderr are excluded.
Event lines above one MiB are discarded. The reader retains only a bounded line buffer and fixed aggregate counters.
Raw stdout is drained through a pipe and never written to an artifact.
The configured model, reasoning, service tier, execution limit, report validation and approval gates remain unchanged.
There is no continuation or retry behavior.

The contract follows the [official CLI 0.171.0 event definitions](https://github.com/openai/codex/blob/rust-v0.171.0/codex-rs/exec/src/exec_events.rs).
Process integration uses an executable transport fixture with success, failure and timeout streams, including credential-bearing payloads.
This verifies host capture and filtering, not a live model execution. The local Docker daemon is unavailable.
Local verification: 12 process integration cases passed, including the existing immutable bundle and report validation processes.
The diagnostic cases also exercise oversized and invalid credential-bearing lines.
Remote current-head CI, configured review and native queue acceptance remain pending.
