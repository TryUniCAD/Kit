# A recovered chunk has two receipts

The [legacy resume run](https://github.com/TryUniCAD/Kit/actions/runs/53320731895/job/165129165425)
returned empty output after a child timed out waiting for repair. The original
failed receipt had no snapshot digest. Recovery wrote a separate receipt, but
discovery admission read only the original. It held every group before the
provider could start.

Keep the original receipt unchanged. Validate the recovery record against its
digest and the child exit, compare the logged report to the recovered snapshot,
then apply the normal plan checks. See [recovered catalogue repairs](../../../../Changes/Research/Supervisor/Runtime/RecoveredCatalogueRepairs.md).
