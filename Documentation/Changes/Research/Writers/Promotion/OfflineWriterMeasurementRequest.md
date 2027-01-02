# Prepare a SOLIDWORKS owner measurement request offline

`re/tooling/sw2026/PrepareWriterMeasurementRequest.py` prepares one authored neutral part for an independent owner measurement.
The adapter uses the existing guarded constructor for a bounded Front-plane line-loop blind boss at the supplied locator and epoch.
It publishes the candidate, preparation manifest, neutral input, and independent expectations as one directory.
The request records their SHA-256 digests and sizes. The owner supplies both control pins and the expected driving depth edit.
See the [offline preparation procedure](../../../../Reference/Research/Writers/CodecWriterQualification.md#prepare-an-owner-measurement-request-offline).

The adapter leaves control access and native measurement to the owner.
It publishes the request with stage `awaiting_native_measurement`.

## Verification

A synthetic Python 3.14 process smoke generated the same bundle twice.
The archive and preparation manifest matched the existing preparation tool byte for byte.
The smoke checked all artifact pins and confirmed that an existing bundle was preserved.
It also checked rejection of a wrong initial depth, a no-op edit, duplicate control paths, a malformed pin, and a candidate digest used as a control pin.
Native measurements, unseen cases, and original part retries remain open.
