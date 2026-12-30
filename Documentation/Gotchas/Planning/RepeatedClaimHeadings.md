# Repeated headings can produce the same planning claim ID

## Expectation

A comparison keyed by board item ID should account for every row in the generated board.

## Actual behavior

The [claim reader](https://github.com/TryUniCAD/Kit/blob/94d88da8335b1183b82334c01ce1ef45e070ba42/re/automation/Planning/Claims.py#L5-L19) derives a claim ID from the source path and section heading.
At `94d88da833`, the same research heading appeared on [line 941](https://github.com/TryUniCAD/Kit/blob/94d88da8335b1183b82334c01ce1ef45e070ba42/Documentation/Reference/Research/AutomationSteps.md#L941) and [line 971](https://github.com/TryUniCAD/Kit/blob/94d88da8335b1183b82334c01ce1ef45e070ba42/Documentation/Reference/Research/AutomationSteps.md#L971).
The [generated board](https://github.com/TryUniCAD/Kit/blob/94d88da8335b1183b82334c01ce1ef45e070ba42/Documentation/Planning/Generated/BoardData.json) contained 5,353 rows and 5,352 distinct IDs.
A dictionary keyed only by ID discarded one of the two identical claims during comparison.

## Workaround

Compare the ordered rows or group all rows for each ID and check the counts and contents.
Keep the separate uniqueness checks for task IDs and PR numbers.
After a planning merge, rebuild the views and run the [freshness check](../../Planning/README.md#verification-and-limits).
