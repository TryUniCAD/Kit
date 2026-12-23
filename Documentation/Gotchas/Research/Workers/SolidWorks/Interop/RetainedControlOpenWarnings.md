# Reopening the retained stock control reports a native warning

## Expectation

A healthy read-only stock control kept open as the owned group's sentinel should be available for repeated quantitative measurements.

## Observed behavior

The public sample at combined revision `517d8d43f292b474f4697bd1cd6fadcc72ec0387` measured its group-leading control, then each case's ordinary `OpenDoc6` call on that same already-loaded path returned errors 0 and warnings 128. The original warning guard rejected every case before authoring. Two retained native attempts and the whole programme log report a 101.183-second failed chunk, with no qualified cases.

## Workaround

Only the stock-control measurement path can retrieve its already-retained read-only document by exact path. It verifies read-only status, the retained roster and unchanged saved hash, then rebuilds and remeasures the control. Its receipt explicitly records `open_call_performed: false` and `basis: retained_readonly_control`. This does not allow warning 128, alter the normal open guard, or reuse a candidate for an independent reopen. Saved case files still execute their original open and diagnostic checks in a fresh owned verifier process. Fresh native validation remains required.
