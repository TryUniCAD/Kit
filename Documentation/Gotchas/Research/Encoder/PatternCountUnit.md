# Local pattern count uses an empty unit string

A dimensionless count might suggest a null unit. The authored D1 driver
uses an empty string. The composed adapter rejects a null unit before
generation because it differs from the original driver.

Use an integer count from two through eight and an explicit empty string
for unit. D3 pitch is in metres. A count change also changes explicit
raised-seed topology, so use the adapter to update both together.
[Offline count and pitch candidates](../../../Changes/Research/Solidworks/ComposedWriterCandidates.md)
remain pending native measurement.
