# Verify SOLIDWORKS feature timestamps

The [timeline classifier](../../../../../re/solidworks/records/DefaultTimeline2026/classify.py) identifies the high and low words in the SOLIDWORKS feature archive.
Each word uses little-endian byte order. The [archive writes the high word first](../../../../Gotchas/Solidworks/Archive/Timestamps/FeatureTimestampWordOrder.md).
The classifier retains the existing JSON tags and filesystem time limits.

Use Python 3.14 and a checkout with the [discovery capture revision](https://github.com/TryUniCAD/Kit/commit/466dcb172dfa3803463e07ccde963ba01671d200).
Run the [replay](../../../../../re/solidworks/records/DefaultTimeline2026/VerifyTimes.py) from the repository root.

```sh
uv run --locked python re/solidworks/records/DefaultTimeline2026/VerifyTimes.py
```

The replay checks the SDK Comments bytes against the resolved feature stream.
It compares both word orders with the UTC modification time inside each archive.
If a source digest or record boundary differs, investigate the capture and decoder before using the report.

At [`26b06a32c`](https://github.com/TryUniCAD/Kit/commit/26b06a32c87c836cd14bbf3067206bdb803590bb), the [process check](../../../../../tests/Research/Census/TimelineTimeTests.py) passed on Python 3.14.6.
All 25 Comments timestamps fell within one second of the embedded time.
Of 377 matched fields, 202 met the five-minute window with the high word first.
The low-word-first control had zero matches and 308 datetime overflows.
The [research record](../../../../../re/solidworks/records/DefaultTimeline2026.md#feature-timestamp-order) identifies excluded rows and clock precision.

A separate compatibility run used 65 temporary copies of those 25 saves with controlled filesystem times.
The [previous classifier](https://github.com/TryUniCAD/Kit/blob/46474a7b5eaf96fb64619b81640febb3d8b20d74/re/solidworks/records/DefaultTimeline2026/classify.py) and the revised classifier produced identical JSON in eight cases.
With five more matches after record 60, the first 60 gave no Comments tag at 0 or 54 matches.
Both versions tagged offset 147 at 55 or 60 matches.
They accepted lags of 0 and 299,999,999 microseconds and rejected −1 and 300,000,000 microseconds.

The historical 961 filesystem times remain unavailable.
The observed correlations do not qualify feature semantics, writer output or native application behavior.
