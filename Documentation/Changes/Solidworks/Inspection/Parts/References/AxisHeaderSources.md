# Temporary axis source logs

Run the pinned SOLIDWORKS reader and inspect `axis_source_feature_id` on
temporary axis points. The reader can verify a producer through the
selected configuration's model header when the producer omits a copy of
the compact surface stamp.

The local archive must corroborate the class and file reference on a
different axis producer. The model header must give the same feature ID,
name, and a unique creation time. For a header match, `axis_source_stream`
identifies the model header and `axis_source_offset` points to the creation
stamp's class reference. The axis remains available when this evidence is
missing or ambiguous.

The pinned offline replay covered 58 sketch sets with 118 temporary axes.
The header corroborated the 12 previously held links, and the other 106
kept their direct producer witnesses. Exact face occurrence, edit behavior,
and native acceptance remain unverified. See the [record evidence](../../../../../../re/solidworks/records/AxisHeaderCreations.md).
