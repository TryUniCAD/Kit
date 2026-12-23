# ACT component name length changes the retained extent

An apparent two-byte suffix on a final ACT record need not originate in that record's own field encoding. In six recorded campaign baseline→edit pairs, an earlier `ACTComponentMetaType.name` changes from `(Unsaved)` to `Untitled`. The UTF-16 name loses one code unit, every subsequent record shifts back two bytes and the bulk length stays fixed. The final record's typed field widths stay unchanged.

Four source-bound long-tail controls show corresponding name reductions of 22→8, 22→8, 21→8 and 16→8 code units, yielding 28, 28, 26 and 16 retained bytes. Across all 14 audited source-related pairs, `newTailLen == priorTailLen + 2 * (priorNameUnits - newNameUnits)` holds with unchanged widths for every other field, frame and record header.

That extent correlation does not determine the byte values. Exact equality with the source-related prior bulk suffix fails for all six campaign edits and all four long-tail controls. Plane reopen retains the same name length and extent while changing its tail. The name-only formula without prior tail length also fails both Plane pairs.

Keep the final typed prefix, metadata-indexed extent and separately retained tail distinct. Compare complete stream reconstruction and the entire preceding record layout before diagnosing a string-count error. Preserve unknown bytes and strict rejection until semantic ownership and permissible values are proven. Do not copy a prior suffix, insert zeros, allow specific literals or infer ignored padding from these observations.

[The audit report](../../../../../re/CadCampaign20261204/FusionActTail/Evidence/Report.json) records the exact source/data pins, field widths and hash-only comparisons. [The native contrast plan](../../../../../re/CadCampaign20261204/FusionActTail/NativeContrastPlan.md) remains root-controlled. No production or conversion acceptance is claimed.
