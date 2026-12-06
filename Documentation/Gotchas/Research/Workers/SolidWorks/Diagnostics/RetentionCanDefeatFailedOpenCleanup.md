# Retention can defeat failed-open cleanup

Expected: when an open operation cannot return its newly opened document because telemetry fails, the failure path closes that document.

Observed: [PR #529 review 6206673723](https://github.com/TryUniCAD/Kit/pull/529#pullrequestreview-6206673723) found that the telemetry cleanup callback called the ordinary `Close` helper. In desktop retained mode, a read-only document or saved-file verification stage caused that helper to record the path and return, leaving an unexpected document open after the operation failed. The earlier telemetry process fixture supplied its own cleanup action, so it did not exercise the retained-mode callback's native document lifecycle.

Failure-only open cleanup must bypass successful-work retention. Validate the returned document path, close it on the owned application, confirm both path absence and restored document count, then remove the closed path from the retained roster. Preserve primary and cleanup failures separately. Keep ordinary successful retention intact. Fresh native cleanup measurement on the combined revision remains required; compiler or callback-process checks alone do not prove that native boundary.
