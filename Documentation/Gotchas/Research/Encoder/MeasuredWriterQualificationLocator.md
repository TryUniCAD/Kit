# Measured writer qualification needs the exact filename

The public SOLIDWORKS part writer derives the encoded locator from the destination.
On POSIX, the neutral document name must match the destination stem exactly.
The writer encodes the destination filename under `C:\KitSdkCandidates\`.
A different filename can cause an early refusal or change the complete archive digest.

Prepare and measure the archive for the exact encoded locator in the qualification contract.
Run the measured regression in a POSIX environment. A Windows temporary destination supplies its own drive and directory to the writer.

[Writer qualification procedure](../../../Reference/Research/Writers/CodecWriterQualification.md)
