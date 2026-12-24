# Decode counted construction lines

The part reader checks the inline line table after the sketch points.
It decodes mode 2 through the existing sketch member reader and requires
flags 12, no external proxy, two distinct point handles and a fully
consumed short line body. The final member must precede an empty text
array. It retains subsequent data and leaves unsupported layouts to the
existing reader. Geometry alone does not establish a revolve selection.

The [sketch loader notes](../../../../../re/solidworks/records/Sketch.md)
describe ordered endpoint handles. Inspect the returned construction
entity, line mode, flags and relation count together.

## Verification

Run the following command at a clean reader root with the frozen
registry and the separate independent evidence checkout.

```sh
python -B re/automation/Acceptance/CountedLines/VerifyConstruction.py --verifier VERIFIER_ROOT --store EXPOSURE_SQLITE --baseline BASELINE --output NEW_REPORT
```

The [recorded run](../../../../../re/automation/Acceptance/CountedLines/Evidence.json)
at 309b07f724 matched line identity, construction status, length and
ordered endpoints across 2,544 two-direction and 2,198 midplane saves.
A second comparison reproduced all 632 retained case records. These are
existing captures and do not add fresh qualification cases.

All 58 part pairs agreed. Across 48 changed documents, 365 native
geometry records became lines and 127 existing lines kept their exact
geometry. Two previously hidden native records surfaced and remain
unresolved. The total outstanding count fell from 21,088 to 20,486.
All 65 linked part documents matched. Missing turbo source remains
held. Twelve generated integration cases cover ordered endpoints and
unsupported layouts. Complete conversion remains unqualified.
