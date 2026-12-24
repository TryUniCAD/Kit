# Captures that decide the boss direction rule

Twelve new SOLIDWORKS 2026 parts were made for the
[frozen requests](PrincipalBossDirectionCaptureRequests.md), bound once and scored
once with the unchanged `principal-boss-direction-4` rule. The rule read the measured
direction of all 12. The [promotion gate](../RulePromotionGate.md) returns
`validated` at the `disclosed_disjoint` level. Native acceptance is not established.

| Evidence | Matched | Wrong | Refused |
|---|---|---|---|
| Training | 8 of 8 | 0 | 0 |
| Wrong answers rejected | 16 of 16 | 0 | 0 |
| Regression | 78 of 78 | 0 | 0 |
| New captures | 12 of 12 | 0 | 0 |

The captures cover six directions with two parts each. A constant answer fits at most
2 of 12 and the plane normal alone 6 of 12.

## How the parts were made

The parts were made through the SOLIDWORKS API by a script, not by hand as
`Operator.md` describes. The script is not in the repository because it is tied to
one machine and to this request set. For each row it:

1. created a new part from the default Part template and checked that it uses millimetres;
2. drew the polygon on the named plane with `AddToDB` on, so nothing snapped or was inferred;
3. made a blind boss with `FeatureExtrusion3`, setting only depth and `Dir` from the row;
4. saved, closed, and checked that no document was left open;
5. reopened the file and read plane, vertices, depth, reversal, bodies, volume and centre of mass from it;
6. closed it without saving and checked that the file hash had not changed.

All 12 saves and opens reported no errors or warnings. Every sketch has no relations.
A control part measured correctly before and after the rows, in the same session.
`CaptureSession.json` holds the raw readings. `solidworks_revision` is the API value
`34.4.1` (build `sw2026_SP04`), not text copied from the About window. Lengths are the
API values in metres times 1000, rounded to nine decimals.

A first set of 12 was discarded before binding: its documents had not really closed,
so its readings did not come from reopened files. No reader or rule saw that set. See
[the gotcha](../../../../Gotchas/Research/Capture/SaveAsRenamesTheDocumentToClose.md).

## Binding

The pre-capture commit is `08eb95038430693b8d9977c517dacdedcdab2adb`. The binder
scanned 708 sources and found none of the 12 hashes. It was given:

- both reader intakes and the retained worker output of the live gap runner;
- the reader output of three earlier gap check folders;
- registry `g1` and the reader runs of registry `g2` of the qualification pipeline;
- an exposure list of all 2,604 sources in the sealed `ScalarExposure` ledger of `g2`.

The batch folders of `g2` were not supplied, because the binder refuses their reserved
paths. Other folders on the machine were not searched.

## Files

`re/automation/Acceptance/PrincipalBossDirectionCapture/` has the binding, the 12
records in `Returned/`, the session readings and the evaluation in `Run/`. The records,
binding and scorer were committed before the rule read a part.

**The 12 parts are not in the repository.** SOLIDWORKS writes the user name and local
paths into every save, and removing them would change the bound hashes. Without the
parts, the gate cannot recheck this evaluation in another checkout.

```sh
python -B re/automation/InferenceGrid/Authoring/Independent/RunBossDirectionCaptures.py --reader READER --returned PARTS_AND_RECORDS --output NEW_DIRECTORY
```

`--stop-before-validation` checks the scorer on the earlier evidence only.

## Limits

- The result is a read rule for one plain blind boss on a principal plane, saved by
  this SOLIDWORKS generation. Thin walls are still refused.
- The captures are six simple profiles from one script and one session.
- The evidence is not called blind: the same agent made and scored the parts.
- No gap was closed, no rule store in use was changed, and no write rule exists.

## Verification

Windows, Python 3.14:

- `CheckDirectionCaptureRequests.py`: 75 checks passed.
- `RunRuleChain.py --prepare --evidence-level disclosed_disjoint`: `validated`, lookup accepted.
- `CheckRuleGate.py`: all process checks passed.
- `CheckRuleReplay.py`: passed, on the separate midplane rule.
