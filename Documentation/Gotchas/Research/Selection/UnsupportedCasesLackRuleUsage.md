# Unsupported cases have no successful rule usage

## Expectation

A new decoder rule can select cases from earlier rule usage or complete diagnostic labels.

## Observed behavior

The retained authoring decoder reports unsupported files with a reason and source hash, but no successful decoded document.
Its ordinary unresolved entries contain paths and reasons, often without format version, record category or missing capability.
See `re/automation/InferenceGrid/Authoring/DecodeCapture.py`.
Excluding cases because those labels are missing would hide inputs that a new rule could support.

## Workaround

The [affected selection](../../../../Changes/Research/Controller/AffectedCaseSelection.md) retains missing axes as unknown.
It selects unknown applicability conservatively and explains that choice.
Use proven native case modes to exclude unrelated modes; never infer qualification from the selection.
Expect broader replay sets until retained evidence supplies more precise labels.
