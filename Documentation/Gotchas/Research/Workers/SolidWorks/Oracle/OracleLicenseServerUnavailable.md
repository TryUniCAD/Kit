# A registered SOLIDWORKS server can refuse the first control

A matching registered executable and an idle desktop can still fail before
SOLIDWORKS opens a known control. The worker returned the same COM error
`-2146959355` on two installations. The application's dialogs distinguished
an unreachable license server on one from a rejected license on the other.

Record the startup failure separately from the control and candidate
outcomes. Release the application lease and retain the invalid batch.
Resume in a new directory once a valid seat is available. The mutex-busy
retry exemption does not apply.

[Two startup attempts and the matching build](../../../../../Changes/Research/Verification/SolidworksPartRequestObservations.md)
