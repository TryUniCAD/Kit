# Direction of a boss on a principal plane

`PrincipalBossDirection.py` reads the direction of the only blind boss of a part:
the normal of the principal plane its sketch references, reversed when word `f8c`
of `moEndSpec_c` is set. It targets the most frequent ranked gap, a missing
extrusion direction. The fifth validation, on
[12 new captures](Offline/PrincipalBossDirectionCaptures.md), passed, and the gate
returns `validated` for reading at the `disclosed_disjoint` level. It closes no gap in
the queue yet.

The measured direction never comes from Kit or from the authoring script. It
follows from SOLIDWORKS measurements: section centre to body centre, the shift of
the centre of mass between two depths, or the body bounds relative to the named
sketch plane.

## Attempts

The rule's formula never changed. After the first attempt its record boundary
check was widened, because it had refused every validation part.

| Attempt | Validation | Result |
|---|---|---|
| 1 | 42 parts, six directions | held: the rule refused all 42 |
| 2 | 8 parts | held: 4 matched, the reader stopped at 4 |
| 3 | 30 parts | all matched, but all point along +Z and 22 share a profile with attempt 2; now regression |
| 4 | 10 thin walls, four directions | held: the rule refuses thin walls |
| 5 | 12 new captures, six directions | all matched |

Attempt 3 was first reported as validated. That was wrong: a rule that always
answers +Z also scores 30 of 30. The [gate](RulePromotionGate.md) now holds such
evidence.

Before attempt 5 the evidence showed: 8 of 8 training and 78 of 78 regression parts match
and no attempt gave a wrong direction. Regression covers all six directions; a
constant answer scores at most 39 of 78. The 42 parts of attempt 1 are in it, so
it is not independent validation.

A trial replay filled a missing direction on 226 of 242 retained parts, closed
only that gap on each and refused 16. It ran before the rule was held, so these
closures are not counted.

## Reproduce attempt 4

```sh
python -B re/automation/InferenceGrid/Authoring/Independent/RunPrincipalBossDirection.py --reader READER --output NEW_DIRECTORY
```

Exit 1 with `"None": 10` under `Validation` is the recorded result.

## Limits

- Wrong answers are rejected on training parts only. Refusal of parts outside the
  scope is seen in attempts 1 and 4 but is not a scored negative.
- The plane comes from the sketch record, which belongs to another feature. The
  replay reports only the owner of the direction field.
- Nothing here is a write rule, a decoder change or native acceptance.
