# SOLIDWORKS feature timestamp word order

The [Windows FILETIME structure](https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-filetime) starts with the low word.
Reading a saved feature timestamp in this order can give a different century or exceed the datetime range.

The [SOLIDWORKS feature serializer](../../../../../re/solidworks/WriterResearch/CmgrOpening.md#inherited-fields-and-first-allocation) writes the high word first.
Read each word as a little-endian unsigned 32-bit value.
In the [P03 Comments trace](../../../../../re/solidworks/WriterResearch/P03CandidateIntent/P03DefaultCommentsTrace.json), the SDK slice starts at stream byte 30.
Use offsets 147 and 151 in that slice for the words at stream bytes 177 and 181.

Keep the filesystem modification time separate from the embedded whole-second save time.
A checkout can change the filesystem time.
The [timeline replay](../../../../../re/solidworks/records/DefaultTimeline2026.md#feature-timestamp-order) compares both interpretations with the embedded time on 25 saved parts.
