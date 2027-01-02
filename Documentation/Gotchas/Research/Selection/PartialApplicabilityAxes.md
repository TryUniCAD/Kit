# Known values do not prove an applicability axis complete

## Expectation

A nonempty diagnostic or mode axis can exclude a rule when none of its values match.

## Observed behavior

A diagnostic from one decoder observation says nothing about an unlabeled second observation or unresolved entry.
A recorded recipe and campaign mode do not establish an omitted native option.
Treating either axis as complete omits potentially affected cases.

## Workaround

Retain unknown diagnostic status across all observations and unresolved entries.
For a `name=value` mode selector, check whether that specific option was recorded.
Select missing options conservatively and record them in the explanation.
Keep known mismatches excluded.
The [selection procedure](../../../../Changes/Research/Controller/AffectedCaseSelection.md#partial-diagnostics-and-absent-options)
records six real ledger and selection CLI controls at `3c0e91bdc3`.
