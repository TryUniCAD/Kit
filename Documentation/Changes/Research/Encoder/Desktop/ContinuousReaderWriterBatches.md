# Durable continuous reader-writer batches

Task `A08-ContinuousReaderWriter` adds a durable controller for repeated finite SOLIDWORKS reader-writer batches. It does not change the catalogue programme or its coverage requirements.

Run the controller from a clean trusted checkout with the same supported source and licensed part template used by the finite desktop batch:

```powershell
python CHECKOUT/re/automation/EncoderRoundTrip/DesktopProgramme.py --root CHECKOUT --directory RUN --source SOURCE --template TEMPLATE --depth-mm 12.31 --depth-mm 18.73 --max-seconds 28800
```

The controller repeats the requested depth cohort in fresh numbered batch directories. Each batch uses the existing finite programme defaults, native controls, measurements, fresh reopen and recovery receipts. The controller admits the next batch only after the previous finite command exits successfully with a `passed` batch result. Extra finite batch options are saved and forwarded. `--batches N` limits the total batch count across resume. Without either limit, the controller continues until a draining control or failure. Repeating a cohort measures continued execution; it does not expand format coverage or establish generalization.

```powershell
python CHECKOUT/re/automation/EncoderRoundTrip/DesktopProgramme.py --directory RUN --status
python CHECKOUT/re/automation/EncoderRoundTrip/DesktopProgramme.py --directory RUN --pause
python CHECKOUT/re/automation/EncoderRoundTrip/DesktopProgramme.py --directory RUN --resume
python CHECKOUT/re/automation/EncoderRoundTrip/DesktopProgramme.py --directory RUN --stop
```

Pause, stop and the duration limit drain the active finite batch. They never kill an active native process. The duration limit applies to each controller invocation and can overrun while its active batch completes. Stop prevents later resume. Pause can be resumed with unchanged saved inputs and runtime. An operating system file lock prevents concurrent controllers for one programme directory. Native application ownership outside that directory remains an operator responsibility.

`DesktopProgrammePlan.json` pins the checkout revision, source and template bytes, finite entry point, depths and forwarded arguments. `DesktopProgrammeResult.json` reports live status. Each `BatchNNNNNNReceipt.json` binds the plan, child exit, log, batch result and optional correction report hashes. Resume validates sealed evidence before admitting another batch. An interrupted, unsealed child blocks resume because its native process may still own the application. Inspect and drain that work through its owner, retain its evidence, and start a new programme directory.

A failed batch stops continuation. If the separately delivered correction command publishes `CodecCorrection/Result.json`, this controller stops for independent native acceptance even if offline repair produced a candidate. The original batch result remains unchanged. The controller does not apply patches or turn offline candidates into accepted native output.

## Verification

New process integration checks use a separate Git checkout and a real protocol child process without CAD. They cover repeated batches, terminal limits, sealed evidence tampering, failed batches, pending native correction, pause draining, input drift and stop controls. They are part of the existing complete-suite discovery and merge-queue execution path. Hosted execution remains pending at publication. No fresh native acceptance or production conversion qualification is claimed.
