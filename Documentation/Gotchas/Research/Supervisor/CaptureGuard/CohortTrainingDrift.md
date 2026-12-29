# Refill selection can outlive its training inventory

Refill reads the frozen inventory and current training rows in one
transaction. The transaction closes before the cohort prepares or
admits native jobs. A later training change can invalidate the selection
even when the selector commit and saved selection files still match.

On a training mismatch, keep the sealed output and exposure records.
Investigate the difference before freezing another baseline from the
complete cumulative history. A saved prepared checkpoint is insufficient
for resuming against changed training rows.

[Cohort training guard](../../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/CohortTrainingAdmission.md)
