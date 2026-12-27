# A ranked investigation can still be queued

A reader investigation appears in the ranking before its report exists.
On 26 December 2026 a single Windows repair pass recorded 20 refusals for
unfinished investigations in its job rows. None of those 20 was in the
settled refusal cache. Each unbound job reached a separate export
process even though export requires a completed report.

Check the current job state before claiming an unbound investigation.
Do not cache this wait as a settled refusal. A worker can finish without
changing the ranking or registry. Always let the exporter verify completed
reports and reconcile existing tickets independently of this check.
