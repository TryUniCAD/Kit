# Windows metadata replacement can fail while readers poll

## Expectation

Writing a temporary JSON file and replacing the observed status file would
provide uninterrupted progress reporting.

## Observed behavior

The private reference decoder reported Windows error 5 from `os.replace` while
the same status file was polled. Twenty-seven archives had already completed
deterministic decoding. Native capture and CAD files were unaffected.
The blocking handle was not observed, so concurrent reader sharing is an
explanation, not a proven identification of the handle owner.

## Workaround

Preserve the failed run. New private continuation outputs use an append-only
journal and a separately created final report, avoiding replacement of the
observed file. Readers consume only complete newline-terminated journal records.
The [native-window packet](../../../../Changes/Research/Capture/SolidworksReferenceNativeWindow.md)
retains the original failure separately from accepted decoder results.
