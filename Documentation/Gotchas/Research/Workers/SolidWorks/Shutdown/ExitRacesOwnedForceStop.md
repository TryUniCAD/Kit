# A process exit can race the owned force stop

**Expectation:** once a phase ends, the owner terminates its worker and SOLIDWORKS, and both terminations either succeed or find a process that has already exited.

**Actual behavior:** Windows returns access denied for `TerminateProcess` on a process that is already exiting but has not yet signaled its handle. `DesktopProcess.kill` checked the handle once, found no exit code and raised, so an ordinary SOLIDWORKS startup crash became an unsafe cleanup failure and voided ten roles. Separately, SOLIDWORKS can exit after its worker succeeds and before the owned stop. That phase has no force-stop evidence, and the resulting `ValueError` rejected every recipe in the batch. Two such batches in a row stopped the live owner on 25 December 2026.

**Workaround:** `DesktopProcess.kill` waits up to 15 seconds for the exit after access denied and still raises when none follows. `DesktopCatalogue.phase` treats an observed exit without an owned force stop as a `native_exit` retry, so the group repeats the phase within its three attempts. Accepted phases still require `forced_owned_cleanup`.

With a process already terminating, the earlier `kill` raised in 12 of 12 trials and the current one returned in 12 of 12. In a stand-in capture phase whose process exits before the stop, the earlier code ended the group with the `ValueError`; the current code retried once and completed with a force-stopped second attempt.
