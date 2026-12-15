# Decoder status process output can outlive its launcher

## Expectation

The saved decoder status process check returns within its 150 second timeout
and verifies the pending observation after a missing project credential.

## Actual behavior

On Windows, the check timed out in `subprocess.communicate` while waiting for
the captured stdout reader, even though the launched process had a return code.
The run had written a pending project status observation and a native verification
receipt marked unverified. The retained evidence does not establish which process
held the output handle or whether the expected final status would have passed.
The checkout revision also changed during the run, so this is not current-head
acceptance evidence.

## Workaround

Keep the process check and its timeout intact. Investigate output handle ownership
and repeat against a stable revision before claiming decoder status acceptance.
