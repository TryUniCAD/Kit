# Correlate captured hole and chamfer semantic fields

The campaign adds an offline research command that checks six source-pinned Fusion hole/chamfer native files against sanitized API measurements. It reads current typed feature/parameter/reference chains through the existing deterministic document reader, including record continuations, and records exact source/data pins and opaque spans.

Run `.venv/bin/python re/CadCampaign20261204/FusionSemantics/Correlate.py --output /tmp/KitFusionSemanticCorrelationNew` from the campaign checkout with Python 3.14. Choose an unused external output. See the [research guide](../../../../re/CadCampaign20261204/FusionSemantics/README.md) for the frozen inputs and field paths.

Verification: six files passed 138 native comparisons. Separate real-process runs rejected an altered native hash and an altered expected parameter value without creating output directories. [The process receipt](../../../../re/CadCampaign20261204/FusionSemantics/Evidence/ProcessChecks.json) binds the tested source, reader revision, ground truth and report.

This completes a bounded correlation artifact only. It does not add production reader/writer support or complete feature decoding. Hole direction, selected topology, final body geometry, the exact seed constraint profile and same-family holdouts remain explicit work. Opaque API attributes remain a separate prerequisite. Historical authoring-call metadata is not used to reconstruct current feature semantics.
