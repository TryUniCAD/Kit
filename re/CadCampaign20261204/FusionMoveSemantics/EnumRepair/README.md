# Feature enum repair

The historical Move handoff retained an explicit declaration-size violation. This stage fixes it without changing enum policy or suppressing checks. `FeatureKind` contains 23 canonical members; the separate typed alias mixin contains 23 compatibility attributes bound to those same enum members. Both declarations meet the current splitting limit.

[RootProcessChecks.json](RootProcessChecks.json) and [ReproProcessChecks.json](ReproProcessChecks.json) record passing steering, Black, Mypy and Pyright for all 19 owned source paths plus 47 native archive compatibility cases. Every canonical member, alias identity, iteration position, value/name lookup, pruned member map, runtime annotation, pickle and JSON wire value is checked against the actual loaded package. FreeCAD remains exhaustive and Move writing stays unsupported.

[DocumentByteIdentity.json](DocumentByteIdentity.json) proves the complete baseline and edited SDK documents serialize byte-for-byte identically to the original Move semantic stage. [SemanticReport.json](SemanticReport.json) repeats all 96 independent native comparisons on the repaired enum source. [SourcePins.json](SourcePins.json) records that source closure. No native application job ran.

The original 33-file manifest and original receipts remain immutable historical records. [AcceptedOwnedFiles.json](../AcceptedOwnedFiles.json) is the refreshed delivery inventory, retaining distinct original and enum-repair test stages. The approved `EnumFeatures.py` change is the only changed original source path; every other original manifest file was read back unchanged.

Run the current checks with `PYTHONPATH=src:. .venv/bin/python re/CadCampaign20261204/FusionMoveSemantics/EnumRepair/RunEnumChecks.py --output /unused/external/ProcessChecks.json`. The optional output defaults to the stage receipt path but always refuses an existing destination before running checks. The older `RunChecks.py` and its expected enum failure describe the historical stage.

Strict Move projection, writing, held-out generalization and vendor conversion remain unqualified. This repair changes no CAD acceptance boundary.

An independent rerun used the former in-place checker output and replaced the first enum receipt. [ReceiptReplacement.json](ReceiptReplacement.json) retains its original claimed hash and explicitly records that those exact bytes are unavailable. The root independent receipt and the current external-output reproduction replace that enum receipt; no historical result was reconstructed. [ExistingOutputRefusal.json](ExistingOutputRefusal.json) proves the new driver refuses to overwrite an existing receipt.
