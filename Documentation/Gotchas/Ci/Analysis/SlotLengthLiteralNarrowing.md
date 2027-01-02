# Runtime checks for a literal slot length mode

The public slot design declares two string literals. Checking the exact string type directly on that field caused Mypy to mark the remaining mode check and spacing calculation as unreachable. See the [type diagnostics](https://github.com/TryUniCAD/Kit/pull/1043/checks?check_run_id=165034658653).

Validate the actual input through an object-typed boundary before using the two declared choices. This keeps both runtime rejection of unexpected values and static checking of the two supported modes.
