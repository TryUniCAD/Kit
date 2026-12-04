# Windows ACT native preflight repair

The root's first ACT contrast attempt, job `87da6e6836e6099360636061739d064c`, process 39528, failed at `native helper source pins differ` before healthy controls, documents or exports. The root independently verified the PC Git source, all four helper hashes and the healthy control. This stage records that handoff and a narrow script repair; it does not claim a native retry passed.

The original script used `str(path.relative_to(root))` for its source-census keys. Windows emits backslashes there, while the accepted `PINS` keys use forward slashes. The imported-module source-key map had the same issue. Hash bytes were not the mismatch.

`CaptureContrastWindows.py` is a new copy with `.as_posix()` at exactly those two key sites, including the imported-key lookup. Every accepted hash, source check, input/control guard, process check and capture operation remains unchanged. Its SHA-256 is `75a1a2d106835897e0a6569b1544afbe7c7e22b141f580b81eca2e09b742672c`.

The root should use this new module path and exact SHA for its reviewed retry through the existing desktop actor, resource gate and PID/creation-time/host/source admission. All task/output names must be new. The function signature and bounded current/no-op/value-edit/restore/reopen sequence are unchanged from [the historical plan](../NativeContrastPlan.md). No native script was executed by this child.

[Receipt.json](Receipt.json) records the exact original/corrected hashes and checks. AST comparison proves that the new script differs only by the requested relative-key expressions, plus Black layout. An actual Windows/POSIX root-relative path example normalizes to the same accepted slash key. Black and AST parsing passed.

The original 16-path audit packet, `CaptureContrast.py`, SourcePins, report and manifest remain byte-identical. This new script lives in a separate subdirectory so the original audit's direct Python-tool roster remains unchanged. The full pinned 39-archive audit was rerun and reproduced report `4cd43696a43c923b51b4a86c01024426f8df80868cf6a7c2ab3d81341b7f3a8e` exactly. [ArtifactIndex.json](ArtifactIndex.json) covers only this new repair stage and its two new maintained documents.

Native retry results, tail semantics and strict Move qualification remain open and root-owned.
