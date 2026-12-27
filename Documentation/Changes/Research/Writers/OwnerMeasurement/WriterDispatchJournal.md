# Offline writer dispatch journal

The [observer target option](PrecreatedWriterTarget.md) lets an admitted owner use the fresh directory reserved by the sequence runner.

Use this option to distinguish a callback that started from one that returned an accepted observation.

## Use

Pass the keyword-only `journal=True` to the existing `run_sequence` function
with the caller's offline adapter and a fresh output directory.

```python
result = run_sequence(phase_inputs, phase_sha256, output, execute, journal=True)
```

The existing four-argument call produces its original result and output layout.
The journal is parent-owned and uses the existing callback, selector, and custody
checks. The output remains pending owner review, with `write_verification` set to
`pending` and `capture_authorized` set to `false`.

## Read the journal

`DispatchJournal` contains separate JSON entries. Each entry carries
the same fresh sequence `attempt_id`. The one-based ordinal and role identify a
dispatch within that attempt.

- `NN-Started.json` is published before the callback. It records the target
  directory, the selector decision file pin, the SHA-256 and length of the
  canonical callback request, and the UTC start time. Canonical request bytes use
  the preflight encoder's sorted UTF-8 JSON with a trailing line feed. The
  callback's `Request.json` can use different whitespace.
- `NN-Completed.json` is published after the selector accepts the returned
  observation and the parent checks the pins. It records callback return time
  in UTC, the start and accepting decision file pins, and the record, worker log,
  and custody file pins. `FinalControl` is the parent dispatch role. Its request
  and worker record retain the selector's `ControlAfter` role.
- `SequenceCompleted.json` is published after all six dispatches complete and
  the sequence reaches pending owner review. It pins the final decision and all
  six completion entries. The successful result exposes its file pin as
  `dispatch_journal`.

File pins record a path, SHA-256, and byte length. Verify the pinned bytes when
reviewing the journal. An unmatched start marks an incomplete dispatch, even if
the worker wrote output files. A journaled attempt is incomplete without its
terminal entry and six matching completion chains. Retain the old directory and
use a fresh directory for a new attempt. The journal adds offline evidence for
the caller and is outside the owner-attestation inputs.

Entries are written to a synced temporary file and published by exclusive atomic
rename. Directory syncing follows the existing platform helper, which flushes
directories on POSIX. The smoke verifies process interruption on Windows. It
does not establish recovery from power loss or a system crash.

## Verification

Run the process exercise from the repository root with Python 3.14 on Windows.

```powershell
python -B re/tooling/sw2026/CheckWriterDispatchJournal.py
```

The exercise uses marker bytes, a synthetic adapter, and the real offline
selector, custody verifier, and reopen preparation. It checks all six phases
with journaling enabled and disabled, the start entry's visibility inside the
callback, and all 13 entries in the completed journal. A forced process exit
after the second worker wrote its synthetic files left one complete dispatch and
one unmatched start. The runner refused to reuse that directory. A wrong record
digest, an altered worker log, and an altered start each prevented completion.
A fresh attempt completed with a distinct ID.

## Log continuity

The journal rechecks the length and digest of each earlier worker log with the retained history. Successful workers can leave an empty log. The process exercise replaces the first log during the second and sixth callbacks. Both changes prevent terminal publication, and a fresh sequence with unchanged empty logs completes.
