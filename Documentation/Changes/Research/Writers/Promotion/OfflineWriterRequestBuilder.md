# Assemble measured writer requests offline

`re/automation/BuildWriterRequest.py` prepares a public SOLIDWORKS part writer request for `codec-patch`.
Supply an explicit base commit, independently recorded expectations, discovery digests, and measured archive selections.
The builder pins sample and envelope bytes from the local commit.
It checks the selected envelope build and applies the existing contract validator before publishing a new JSON file.

See the [offline preparation procedure](../../../../Reference/Research/Writers/CodecWriterQualification.md#assemble-a-request-offline).
The result is a request for qualification. Receipt authenticity, held-out behavior, and original part retries require separate evidence.

## Verification

A synthetic Python 3.14 process smoke exercised request creation from two committed cases in a temporary Git repository.
Repeated runs emitted identical pins despite a working-tree edit.
The builder refused discovery overlap, a missing archive build, and an untracked envelope.
An existing output kept its original bytes.
The smoke used synthetic inputs and made no CAD calls.
