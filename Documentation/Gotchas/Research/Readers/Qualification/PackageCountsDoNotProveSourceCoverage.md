# Package counts do not prove selected source coverage

## Expectation

A verified 79-document package should contain one receipt for every selected source.

## Actual behavior

The original verifier checked each receipt's membership in the selection and matched document and receipt hashes by archive path.
It did not track source identities across receipts.
An archive containing 79 differently named copies of one valid pair passed when its member and archive hashes were rebuilt consistently.
The other 78 selected inputs were absent.

## Workaround

Reject duplicate paths in the selection and repeated receipt source paths.
Require the complete receipt source set to equal the selected source set.
Retain fingerprint, document binding and archive integrity checks.
Use explicit failures so optimized Python retains the refusals.

[Process evidence](../../../../../re/OfflinePartCorpusReplay/SourceCoverageChecks.json) records the old acceptance, repaired refusals and unchanged original archive passing with 79 unique sources.
