# Retain native edited files before measurement cleanup

## Expectation

A failed saved-edit comparison retains the native file that produced the disagreement.

## Actual behavior

The existing measurement generator removes its temporary native directory when the observation lifetime ends.
The verification report retains measurements and checks, but the edited input is otherwise deleted.
The campaign's first failed attempt therefore lacked those raw edited inputs for further inference.

## Workaround and evidence

The campaign wrapper copies source and edited parts, requests and responses before the measurement generator closes.
It retains the existing fresh-process verification, control checks and pass criteria.
The final attempt preserves these inputs under each run's `NativeInputs` directory.
Their hashes bind subsequent deterministic inference to actual failed bytes.

See the [campaign change entry](../../../Changes/Research/Automation/SolidWorksSerialTen.md).
