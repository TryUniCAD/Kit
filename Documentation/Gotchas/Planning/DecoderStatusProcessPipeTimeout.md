# Decoder status process output can outlive its launcher

## Expectation

The saved decoder status process check returns within its 150 second timeout
and verifies the pending observation after a missing project credential.

## Actual behavior

On Windows, the check timed out in `subprocess.communicate` while waiting for
the captured stdout reader, even though the launched process had a return code.
The first run had written a pending project status observation and an unverified
receipt. A later stable run reached the catalogue's automatic native verification
stage and started a SOLIDWORKS measurement despite the intended offline fixture.
The owned launcher tree was stopped. A remaining SOLIDWORKS process had no
established ownership and was left untouched. No native acceptance is claimed.
The earlier run's checkout revision changed during execution, so its result is
not current-head acceptance evidence.

## Workaround

The process fixture supplies an unavailable verifier, refuses remote dispatch,
and blocks application setup and native cases before importing the runner. Its
guard probe verifies these bindings in a separate process. The verifier retains an `api_unavailable` report and
false qualification flags. Keep the 150 second deadline and status assertions;
this fixture does not establish native verification or conversion acceptance.
