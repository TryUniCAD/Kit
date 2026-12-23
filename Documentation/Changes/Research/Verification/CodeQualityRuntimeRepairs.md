# Code Quality runtime repairs

The scene research probe now supplies both required codec hooks.
Code Quality finding 2428 identified the constructor failure before any scene decoding.
The probe also closes its ZIP archive after reading scene members.

The focused Fusion verifier now uses explicit failures instead of removable assertions.
Finding 2168 identified a dictionary mutation inside an assertion.
Optimized Python removed that mutation and both final fixture verification calls.
All checks in this verifier now remain active with `python -O`.

Run the probe with Python 3.14 and saved F3D paths.
Run `Verification/FocusedRevolves.py` from `re/Fusion/Study` with that directory on `PYTHONPATH`.
These commands inspect existing research fixtures. They do not establish native CAD acceptance.

## Bounded task register

Task `CodeQualityRuntime20261203` is active, owned by `jdharcourt`.
Agent: T3 Code Codex `/root`, session `codeql-quality-20261203`. Runner: OpenAI.
Branch: `fix/codeql-quality-20261203`. Delivery: [PR #454](https://github.com/TryUniCAD/Kit/pull/454).
Dependencies: existing committed scene and focused feature fixtures, Python 3.14.
No exclusive native resource is required.
Exit: both process boundaries pass in normal and optimized Python, with current-head CI and configured approval.
Native project synchronization is pending because the active credential lacks `read:project`.
Other findings and broader conversion requirements remain open.

## Verification

Added four process integration cases to the existing complete test suite.
The scene probe consumes both saved graphics controls in each Python mode.
The focused verifier consumes the tracked revolve, shell and extrusion fixtures in each mode.
Execution is deferred to remote CI under repository local execution policy.
No local test pass or native acceptance is claimed.

PR revision `7cbf4a1515ec8ae8a1264de094a5204626048794` failed steering and path policy checks.
The repair shortens the test identifier and places the new documentation in focused subfolders.
Current-head remote policy checks and configured approval remain pending.

## Queue conflict repair

The administrator requested dequeue, conflict repair and requeue on 2026-12-03.
The preceding candidates landed at main `9b7e29207209788935cc5cab29f627a40d3f1715`.
The merge preserves both task claims and the earlier CycloneDX queue repair observation.
Generated planning views are rebuilt from those combined sources.
Fresh current-head CI and review must pass before requeue.
Native queue acceptance remains required before merge.
