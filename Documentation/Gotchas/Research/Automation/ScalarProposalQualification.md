# Held proposals can bypass field projection

A working source with an unknown build can produce a held proposal
without calling the qualified projector. Checking scalar history only
inside that projector leaves the proposal and training cache unguarded.

Use [batch preflight](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/ScalarBatchReplay.md)
before training or cache access and repeat the qualification check before
saving the proposal. A held result grants no admission.
