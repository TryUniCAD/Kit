# The final indexed payload can include preserved stream slack

A direct comparison of an emitted entity payload with the final indexed span can appear to lose bytes. The final ACT span can include bytes that `DecodeSegment` retains separately as `ParsedSegment.BulkSlack`. `EmitDocSegment` appends those bytes to the emitted bulk stream.

In the campaign's edited chamfer file, segment 1, object 9 is `RevGUIDACTDataManyMetaType`, GUID `ABC8C0E3-50FB-4E8C-AFF3-116759A36073`. Its indexed span contains 390 bytes. The typed record emits an identical 388-byte prefix. The remaining bytes, `76 61`, are preserved as two stream slack bytes. Both the unchanged source snapshot and the new attribute codec produce the same result.

Compare complete segment metadata and bulk bytes with `EmitDocSegment`. For a record comparison, account for the separately retained final slack. Do not silently drop it or infer a new field from it. This observation does not establish the meaning of the preserved slack bytes.

Input SHA-256: `b930f38b8b70a3b9d87a133f4343c3a1aaaa05fd679e8406f7c8247236c46877`. Original final span SHA-256: `0d2395621e59ed27477921f9b5bb8ac978ac60343085453c4ed904d1f76e57cb`. Emitted record prefix SHA-256: `964379a9e494f2b80d6c1bfc3eba54c2bde82fa49b32df63b632836e2b33b65d`.
