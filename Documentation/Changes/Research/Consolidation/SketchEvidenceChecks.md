# Offline sketch evidence checks

Task `A08c-SketchPromotion` needs the inventory and source checks in the same
checkout as the diagnostic worker. The correlation process also needs the
identity verifier, its owner and creation-order checks, and the archive comparison
helpers. This delivery keeps these imports together for the research checks in #766.

## Run the diagnostic

Use a trusted decoder checkout at its full committed revision. Select discovery
inputs through the research pipeline. The manifest needs a discovery role,
a split receipt SHA-256 and a nonempty samples array. Each sample needs a
discovery role, absolute path and SHA-256. Authenticate the split before export.
Keep inputs and reports private and use a new output path.

```sh
python re/automation/Acceptance/SketchPromotion/Run.py \
  --root "$PWD" --revision "$(git rev-parse HEAD)" \
  --manifest /private/Discovery.json --output /private/NewReport.json
```

The worker compares two independent reads. The owner and correlation fixtures
exercise the verifier with controlled records. A successful report establishes
neither portable sketch semantics nor native acceptance.

## Verification

All four process checks under `tests/Research/SketchPromotion` passed on Python
3.14 against decoder revision `8465dc35b14f776518539458c4622b982f390bde`.
They cover repeatability, refusal of held-out inputs, owner scope and correlation.
No CAD application ran. The [research register](../../../Reference/Research/AutomationSteps.md)
retains the remaining qualification work.
