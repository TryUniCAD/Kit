# The round-trip packer requires a measure run

## Expectation

Five successful `phase` observation records supply the inputs for the round-trip packer.

## Actual behavior

The [packer](../../../../re/tooling/sw2026/PackEncoderRoundTrip.py) requires a passing observer `measure` result, worker logs, and two matching guarded build directories.
The separate owner phase requests supply pinned observations and the saved derivative.
The trailing control in those requests can finish before the fresh reopen.

## Workaround

Use the [offline owner comparison](../../../Reference/Research/Writers/CodecWriterQualification.md#compare-the-five-owner-observations-offline) to check and retain those inputs for owner review.
Keep write verification pending until the required measurements and complete packaging inputs are available.
