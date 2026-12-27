# Preserve the frozen direction predictor during verifier updates

The direction plan checks every implementation file against its recorded
digest. Restore OperationFields.py to its exact frozen bytes and keep the
independent verifier's extra provenance in VerifierObservations.py.
CaseEvidence requests those pins only for verification. The helper looks up
the original completed job again, rechecks the exact checkpoint and measured
file, and attaches the bundle member and measurement digest to each save.
The scalar preflight retains the same control and roster checks.

Follow [the fixture guide](DirectionFixtureOwner.md) with the original split
and generator. Include the prior evidence archives when using sparse checkouts.
Freeze verifier inputs with the new module before attempting independent
validation. Old verifier snapshots with changed dependencies must stay held.

On Windows the committed split at 4e90cb3f48 produced all twelve planned
requests without changing the rule or evidence. A synthetic controller
replay recovered three bundle and measurement pins and refused an altered
measurement. With the evaluation exporter from 4581173fa9, a simulated
preflight accepted twelve rows and refused disclosure, vector changes,
missing rows, a stop marker and missing settlement. The simulated observer
used the private route. Its non-synthetic flag is not native evidence.
No SOLIDWORKS run or unseen validation was performed.
