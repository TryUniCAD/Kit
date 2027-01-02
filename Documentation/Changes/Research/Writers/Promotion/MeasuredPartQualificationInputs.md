# Measured SOLIDWORKS part qualification inputs

Public SOLIDWORKS part writer qualification now binds each case to a pinned offline measurement envelope and an exact destination filename and locator.
Baseline and candidate observations use the same read-only envelope and the public conversion command.
Regression replay verifies the envelope again. The probe checks the written archive against the selected measured digest and length before semantic readback.

Use the [writer qualification procedure](../../../../Reference/Research/Writers/CodecWriterQualification.md) to prepare the contract.
The qualified destination mapping uses POSIX. The connector requires existing independent measurement evidence for each case.

A synthetic process smoke exercised the committed-envelope probe and regression entry points with a substitute CLI.
It checked filename and envelope delivery, successful readback, and refusal of a mismatched archive, altered envelope, missing pin, and wrong locator.
It also replayed ordinary reader and non-SOLIDWORKS writer contracts. Docker and native CAD acceptance remain unverified.
