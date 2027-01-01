# Selecting a part request can omit a compressor variant

The writer request ID identifies a design. The same design can have two distinct file hashes. For example, the [two packets](https://github.com/TryUniCAD/Kit/tree/e8e0ebc4c3315c61e11f5eccb0b36b29939b7219/re/solidworks/measurements/2026/PartWriterNative47) each contain `circle-gamma` with a different digest.

At [the original batch revision](https://github.com/TryUniCAD/Kit/blob/a681d4a51f74c8e8803c706f35565389f0a25be6/re/tooling/sw2026/RunPartRequests.py), the filtered plan checked that an ID appeared at least once. A missing compressor packet could reduce this request from eight sessions to five without an error. Repeating a row could count one file twice.

Prepare both sets. Check that the [planner](../../../../../../re/solidworks/records/PartWriterNativeBatch2026.md) finds every selected compressor and ID pair exactly once. Keep the candidate and edit digests with their compressor when recording measurements.
