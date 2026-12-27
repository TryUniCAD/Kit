# A report pin can survive a withdrawn validation case

The report digest stays the same when a comparison returns to pending or an
archive reservation disappears from the exposure database. Checking just
the report bytes can therefore leave a stale readiness result.

Use the [owner-controlled exposure database](../../../Changes/Research/Working/Rules/BlindAdmissionHistory.md)
and repeat the check under a writer reservation before claiming submission.
Keep the latest exposure history independently of the report.
