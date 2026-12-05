# Fixed ACT extent does not fix tail values

The new native current/no-op/value-edit/restore/reopen sequence holds the ACT component name and bulk extent fixed after its first reopened export. Each export has two retained tail bytes. Nevertheless, its tail hash changes after a value edit, stays changed after the exact original parameter expression/value is restored, and changes back after reopening the restored archive.

The current/no-op/reopened states share one hash; value-edit/restored share another. Both hashes can occur with the original native parameter value. This disproves deriving tail bytes from that value or from the cumulative extent formula alone. The older source-bound corpus also contains other arbitrary two-byte tails and longer tails.

Preserve hashes and unresolved ownership. Do not infer a Boolean dirty flag, fixed padding, literal allowlist or permission to ignore these bytes. Exact prior-suffix equality holds in only two of the five adjacent comparisons. The layout correlation establishes neither a serialized semantic owner nor a generative value rule.

[The provisional native stage](../../../../../re/CadCampaign20261204/FusionActTail/NativeContrast/README.md) binds every actual export and public parameter/name observation. Its original area postassessment remains failed/pending separate independent area/pose verification; these facts do not relax full admission or strict Move acceptance.
