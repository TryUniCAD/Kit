# Qualify and replay a supplied writer candidate

Use `codec-patch --replay-writer-contract` after assembling a measured writer
request. Supply the settled inference receipt, replacement source JSON, and
local qualification image ID. See the [writer qualification procedure](../../../../Reference/Research/Writers/CodecWriterQualification.md#qualify-and-replay-a-supplied-candidate).

Replay checks the generated contract from the Git index against the same pinned
inputs and reference decoder inside the qualification sandbox. Patch publication
requires every replayed case to pass. The result records the input and contract
digests alongside the replay case count. The opt-in applies to measured public
SOLIDWORKS part contracts and produces a patch for review.

## Verification

A synthetic Python 3.14 process smoke exercised the request builder, staged
contract replay, patch publication and failure handling with a simulated
qualification observer. Native acceptance and original part retries remain open.
