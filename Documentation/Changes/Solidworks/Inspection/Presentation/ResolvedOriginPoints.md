# Decode resolved sketch origin proxies

The part reader follows a compact external point wrapper to the unique
origin feature in the resolved stream. The local point handle must agree
with an inline axis declaration and the saved sketch coordinates must
be zero. The point carries `origin_feature_id`, `origin_point_slot` and
the complete member span. The display label does not determine ownership.

The reader supports counted interior points with an earlier matching
wrapper definition, a local origin target and no optional transforms.
Other proxies, alternate tails and ambiguous owners remain outside this
rule. No configuration layout was changed.

## Verification

Run the comparison at a clean reader checkout with pinned source blobs,
two paired supervisor result directories and an unused report path.

```sh
python -B re/automation/Acceptance/OriginPoints/Compare.py PREVIOUS CURRENT REPORT
```

[Paired replay](../../../../../re/automation/Acceptance/OriginPoints/Evidence.json)
covered 58 parts and five assemblies with 65 matching component links.
The [changes](../../../../../re/automation/Acceptance/OriginPoints/Changes.json)
include four origin points, four horizontal and two vertical bindings.
Three existing bindings now fail the handle checks. Five previously
unbound inline declarations still lack compatible points. The missing
turbo source remains held. No fresh native acceptance was performed.
