# Direction evaluation custody

Run the [one-shot owner comparison](DirectionOwnerComparison.md) first.
Save its output digest separately. In the same private owner environment run

```powershell
python -IB re/automation/InferenceGrid/Authoring/Independent/DirectionEvaluation.py --request PATH --request-sha256 SHA256 --report-sha256 REPORT_SHA256
```

The owner records the sorted claims in the report. After flushing and rereading
the report, it commits a final exposure token bound to the exact report bytes.
A crash before this commit leaves the controls consumed. The reconciliation
command rejects that report and older reports without this token.

The command checks the request, frozen inputs, twelve files and sidecars,
and both depths for all six signed directions. It reads the exposure ledger
without modifying it and checks exclusive ownership of all fifty claims and
the report token. A second worker claiming any token blocks preparation.
The final check uses one ledger snapshot. These checks cover current custody.
They cannot reconstruct deleted history or authenticate the native origin of
a supplied measurement.

The command creates a new private file beside the report using the suffix
`.rows.json`. It returns only a status, count, digest, synthetic flag and scope.
Keep the rows private. A failure returns exit 3. Preserve incomplete files for
investigation and never reissue an already charged comparison.

The file declares `validation_evidence` as `unadmitted`. This intentionally fails
the gate until an independent owner establishes blindness and measurement
provenance. No publication, model call, CAD session or write rule is enabled.

A Windows process smoke used a synthetic split with simulated archive streams
and predictions. The command prepared twelve rows and refused an existing
output, a missing settlement token, contested custody, an altered report,
a stop marker and a disagreement. No native case ran.
