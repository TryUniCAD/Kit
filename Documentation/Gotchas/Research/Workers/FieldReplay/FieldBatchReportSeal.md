# A validation report hash alone does not seal field replay

## Expectation

A field batch pinned to the validation report hash might appear to have the same qualification as the verifier.

## Actual behavior

The verifier records a completed seal for the exact report and separate projection history in the exposure store. The field batch previously checked the report hash but did not call the verifier's qualification gate. Observation-version 1 file entries also include measurement provenance, observed values and build, so the earlier abbreviated entry comparison cannot match them.

## Workaround

Keep the report and matching exposure store together. Check the verifier's qualification before replay and before publishing, and compare the complete observation entry. The [field batch change](../../../../Changes/Research/Supervisor/Catalogue/Integration/SealedFieldBatchReplay.md) records synthetic verification and its limits.
