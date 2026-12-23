# Feature kind declaration split

`FeatureKind` now declares its 23 canonical wire members separately from its 23 legacy `K...` compatibility attributes. `FeatAliases` supplies typed `ClassVar[Self]` declarations; `BindFeatMut` binds those attributes to the actual canonical members after enum construction. The wire enum base and every other enum remain unchanged.

Iteration, member order, canonical name lookup, value lookup, pruned `__members__`, alias identity, pickling and JSON wire values remain consistent. Both declarations meet the 30-logical-line limit. This resolves the explicit 45→47-line violation recorded in the historical Move implementation handoff; no steering suppression or baseline update is used.

[The enum repair stage](../../../../../re/CadCampaign20261204/FusionMoveSemantics/EnumRepair/README.md) records real package/process checks, complete before/after native document byte identity, archive compatibility and refreshed source hashes. Original Move evidence remains historical and immutable. No strict projection, writer or feature-family qualification is added by this repair.

The reproduction checker accepts `--output` and requires an unused destination. An existing receipt is refused rather than overwritten. Its receipt replacement record preserves the first enum receipt's claimed hash after an independent in-place rerun replaced its bytes; current source-bound root and external-output receipts provide reproducible replacement evidence.
