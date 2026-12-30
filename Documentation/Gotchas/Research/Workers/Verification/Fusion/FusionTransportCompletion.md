# A completed CAD service job can contain a failed Fusion result

## Expectation

A transport job in the `completed` state might appear to confirm that Fusion ran the submitted script.

## Observed behavior

The [paired source control](../../../../../Changes/Research/Controller/Admission/PairedSourceReplay.md#windows-control) had an idle service and an installed add-in.
Fusion started in a new process. Its sign-in window was hidden on the interactive desktop.
The service reached its 540-second deadline. It returned `completed` at the job level and `failed` in the application result.
The response contained no control measurement. The process stayed open with a recovery marker.

## Workaround

1. Check the application result, control observations, expected build and owned process identity separately from the service state.
2. Keep the application resource unavailable. Retain the failed result and controller receipt.
3. Match the recovery marker to the original job. Check the [sign-in window](../HiddenFusionSignInCanBlockNativeJobs.md) in the interactive session. A background shell can miss that window.
4. Restore normal sign-in and close the owned session normally. Verify exit and an idle service before using the supported recovery command.
5. Start the control as a new job. Keep the old result unchanged.

A successful sign-in alone supplies no CAD evidence.
