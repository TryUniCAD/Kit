# Inline point-line field survey

`re/automation/InferenceGrid/PointLineModeAudit.py` inventories inline point-line scalar words using pinned research reader outputs. Invoke it with `--root` pointing to the checkout containing the pinned source assets, `--pipeline` pointing to the reader output directory, and `--output` naming an unused output file. It checks source, receipt and neutral document hashes and records skipped inputs.

This is a partial survey of class declarations, not a decoder rule or native verification. See the [finding](../../../../../re/solidworks/records/PointLineModeSurvey.md).

Two runs against the pinned `UnifiedProxies01` reader output each reported 33 declarations and three skipped streams and produced identical SHA-256 output `a2fad5c09ee4cb673a7e5a2b20346981efc0b76564521c3d35d95c5adab1edf9`. REA full-loader searches exceeded 330- and 900-second startup bounds. A targeted attempt with two analyzers disabled produced no snapshot or trace within its 480-second bound.
