# Programme run controls cannot be forwarded to the catalogue child

The programme-backed public run command owns directory, resume/pause and timing
controls. Passing `--prepare-only` as a forwarded catalogue argument does not
prepare a plan: the programme rejects that control before creating the run.
This was caught by static inspection before the proposed command was executed.

Use the existing absolute `RunFeatureCatalogue.py` from the exact trusted source
checkout with `--batch-format solidworks --prepare-only` for plan inspection.
Use a new directory and explicit committed cases, retain its plan/receipts, and
verify the case roster. Use a separate new programme directory for actual native
execution. This does not bypass the native owner's authorization or source pins.

The observed guard is `re/automation/EncoderRoundTrip/CatalogueProgramme.py:217`
at composed source `427d7c5c1578ffb8bf5a9366ef1996fe2d9201f1`.
