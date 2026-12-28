# Prepare writer measurement phases offline

Use the [writer qualification guide](../../../../Reference/Research/Writers/CodecWriterQualification.md#prepare-observation-phase-inputs-offline)
to verify an owner bundle and prepare the SOLIDWORKS observer's phase requests on Windows.
Supply separate request, expectations, control and executable pins.
The connector checks the pinned bundle members and regenerates the candidate from its neutral input.
The original and edited controls are read separately to check their file digests.

The connector publishes a custody record and four phase requests to a fresh directory.
The candidate phase contains the expected edit in metres.
The controls have distinct input pins and receive no edit.
The later reopen needs the native saved derivative.
Write verification and native comparison remain pending.

## Verification

A synthetic Windows Python 3.14 process smoke checked four phase requests, deterministic output,
and 21 refusals covering changed or missing inputs, inconsistent bundle records and occupied destinations.
It verified that the bundle remained byte-identical.
The smoke blocked native process launch and COM imports.
The existing preparation smoke also passed, including byte parity with the original preparation tool.
