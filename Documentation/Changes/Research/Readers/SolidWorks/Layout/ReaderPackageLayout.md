# SOLIDWORKS reader package layout

The rectangle projection modules now live in the `Core/Rectangle` package and sketch reader checks live in `Core/SketchReader`. Their callers use the new module paths. This keeps both parent directories within the tracked file limit without changing reader behavior or test discovery.

This change does not add format support or establish native acceptance. The full tree path policy passed for 24105 paths and the rationale policy passed for 7380 Python files. Pull request CI remains pending.
