# Observer phase input scope

## Expectation

A prepared owner bundle can supply the inputs for the existing round-trip observer.

## Actual behavior

The observer's `phase` command reads one pinned file and optionally applies a depth edit in metres.
Its separate `measure` command compares observations against a fixed case list with predefined profiles and depths.
An owner bundle for an arbitrary profile supplies no such case.
The reopen phase also needs the derivative digest returned by the candidate phase.

## Workaround

Use the [offline connector](../../../Reference/Research/Writers/CodecWriterQualification.md#prepare-observation-phase-inputs-offline)
to prepare requests for `phase`.
Reserve the reopen request until the native derivative exists and its digest is verified.
Use independent profile and control evidence for subsequent comparison.
