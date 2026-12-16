# Standalone SOLIDWORKS rectangle partition proof

`convert.open_document` qualifies the empty active partition for a standalone
rectangle when the closed sketch history agrees with the typed partition.
The selected configuration must contain two complete frames, an active world
with no body and a matching rollback history. The reader retains the native
payloads and preserves the empty body roster in both read modes.

The reader keeps `sldprt.rectangle_partition_unqualified` for incomplete or
unsupported partition state. A decoded solid still prevents the standalone
rectangle projection. This check covers the selected kernel profile and
does not establish full source inventory or native conversion acceptance.

The 22 rectangle integration cases passed. They include the six independent
P01 reopen fixtures in both read modes and checks for missing history,
trailing bytes, conflicting geometry and additional modeling owners. A
separate offline run verified the same empty state on 18 distinct Run34
archives, after checking each input digest against its capture receipt.
All 36 strict SDK reads cleared the diagnostic.
[Source and result pins](../../../../../../re/CadCampaign20261204/SolidWorksRectangleSemantics/Evidence/TypedRectanglePartition.json)

The `A04c` follow-up covers the typed partition check. Stephen316 / Codex owns
the change on `codex/rectangle-partition-proof`. The driving dimension project
item `PVTI_lADOFJcHKs4BtfoKzhMcWzA` is In Progress. The change depends on
the existing P01 and Run34 source receipts and the typed Parasolid history
reader. Delivery requires the retained readback, current CI and configured
approval. Native qualification remains open.
