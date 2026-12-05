# Windows desktop session pins can become stale

## Expectation

A desktop session identifier recorded during a previous CAD batch remains valid for the next owned launch.

## Actual behavior

The ACT field pilot expected session 4, but the current active console was session 1.
The identity guard stopped the first job before it opened a document.
The service completed its owned cleanup, and a read-only process inventory found no remaining Fusion process.

## Workaround and evidence

Read the current interactive session immediately before a bounded native window.
Bind the actual launched executable, PID, creation time and session before opening files.
Record observed identity before enforcing the guard so failures retain their cause.
Stop and retain a failed preflight; repair its evidenced assumption before a separate admission.
Keep owned cleanup and unrelated-session protections intact.
The [failed attempt](../../../../../../re/CadCampaign20261205/ActStorage/Attempt1Outcome.json) and [successful repaired outcome](../../../../../../re/CadCampaign20261205/ActStorage/NativeOutcome.json) retain both results.
