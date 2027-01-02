# Resolve driving diameter scalars behind rounded metric labels

The SOLIDWORKS reader automatically checks metric diameter labels against
the source display precision. A unique same-name driving scalar on the
owner must have a native identity and one operand. When its exact value
falls in the display interval, use the stored binary measurement and retain
the original text, native offset and operand. The interval includes two
representable steps at each boundary for the measured binary tie cases.
The measurement itself is never rounded to the display value.

No new binding is inferred from duplicate names, absent identity, display
roles, unsupported precision or conflicting values. Existing exact-value
and inch paths remain in place. The result is a dimension read, with no
new claim of construction, conversion or full source qualification.

## Verification

The [native comparison record](../../../../../re/automation/Acceptance/RoundedDiameter/Evidence.json)
at da9aeef06c covers 203 verified saves from 29 Run04 cases and 140 saves
from 20 separate cases in Run06, Run08 and Run13. The groups share no
case, checkpoint or archive hash. Only catalogue-verified outcomes were
eligible. Each decoded diameter matched its re-opened measurement and
referenced circle within relative error 1e-12. Four process checks passed
through the existing inch roster and metric feature stream harness.
All 58 pinned part documents retained the same digests as the preceding reader.
