# Sketch startup smoke needs Windows

The sketch lifecycle smoke checks receipt verification and starts a disposable process
to exercise the Windows startup helper. The Linux queue process cannot launch
`powershell.exe`. The receipt verification cases are portable.

Run the portable receipt cases in the generic suite and exercise the real startup helper
in the Windows platform shard. The Windows case still checks that one refused readiness
probe stops the startup path and records cleanup of its disposable process.
