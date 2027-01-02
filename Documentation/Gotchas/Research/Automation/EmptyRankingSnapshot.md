# Empty rankings have no job snapshot

The status reporter used the first job's snapshot to group the queue by stage.
After the final gap disappears, the selection has no decisions and the controller has no job from which to take those pins.
Dereferencing that snapshot prevents the final report.

Return an empty stage map only for the empty selection with no snapshot. Keep the normal checks for populated queues.
An empty queue alone proves no conversion. The [whole-part process check](../../../Changes/Research/Working/Status/WholePartEvidence.md) exercises the empty selection against a real temporary ledger.
