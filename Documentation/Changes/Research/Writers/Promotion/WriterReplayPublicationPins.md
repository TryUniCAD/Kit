# Bind writer replay to the published patch

`codec-patch --replay-writer-contract` records the proposed Git tree before replay.
It compares the staged modules and contract with the supplied source and generated contract bytes.
A mismatch prevents publication. The command builds a fresh replay checkout from the pinned base and verified module blobs.
After replay passes, the command generates the patch from the same Git tree.

Use the [writer qualification procedure](../../../../Reference/Research/Writers/CodecWriterQualification.md#qualify-and-replay-a-supplied-candidate).
The command continues to publish a patch for review for measured public SOLIDWORKS part contracts.

## Verification

A private Python 3.14.6 process smoke used two synthetic cases, real Git staging and a simulated qualification observer.
The baseline replay published a patch and `git apply --index` reproduced the candidate and reported contract digest.
A change to the mutable index during replay produced the same patch bytes.
A staged source mismatch, staged contract mismatch, and failed replay each refused publication.
Native acceptance and original part retries remain open.
