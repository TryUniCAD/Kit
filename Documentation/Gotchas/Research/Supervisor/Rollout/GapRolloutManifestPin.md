# A rollout manifest pin does not verify its contents

## Expectation

A preflight that accepts a manifest SHA-256 pin may appear to validate the manifest and its referenced files.

## Observation

The gap rollout preflight checks the ticket binding's manifest pin for lowercase SHA-256 syntax only.
It does not read the manifest or compare its digest with the pin.
A clear report therefore does not prove isolated repair manifest integrity.

## Workaround

Verify the manifest and its referenced files separately before deployment or rollback.
Keep the operator fence in place until the required evidence is complete.
See the [preflight reference](../../../../Reference/Research/Supervisor/GapRolloutPreflight.md).
