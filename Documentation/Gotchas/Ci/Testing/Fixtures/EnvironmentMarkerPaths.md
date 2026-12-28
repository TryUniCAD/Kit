# Fixture marker paths are filesystem inputs

## Expectation

An offline fixture reports that native verification was refused without accepting an arbitrary file destination.

## Actual behavior

The initial guard wrote a marker to an environment-selected path. CodeQL reported `py/path-injection` at that write in [the path preflight](https://github.com/TryUniCAD/Kit/actions/runs/49544667629/job/152542950451).

## Repair and verification

The refusal marker now uses captured stdout, and the standalone guard probe writes its unavailable-provider report only inside a process-owned temporary directory. The status process still verifies the actual unavailable report, false qualification flags, pending project observation and original 150-second limit. It also supplies an environment-selected marker path and requires that no such file is created. Native dispatch, application setup and remote dispatch remain blocked before runner import. Focused typing, steering and formatting pass; fresh hosted security and process checks remain required.
