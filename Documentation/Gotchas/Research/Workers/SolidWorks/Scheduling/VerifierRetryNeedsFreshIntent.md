# A verifier retry needs a new scheduling intent

## Expectation

A confirmed failed verifier can retry independently, and a changed baseline can trigger re-authoring without leaving a stale scheduling entry.

## Observed behavior

Review of the first coordination prototype found that verifier admission consumed its author-exit intent, while failed verifier exit did not restore one. The next retry would refuse before launch. The same stale-entry lifecycle could make re-authoring wait behind its own verifier intent. These issues were found before licensed execution of the prototype.

## Resolution

After confirmed failed verifier exit, restore a preparing intent for its retry. Before first-phase admission, cancel that group's stale verifier intent. Unconfirmed exit still blocks launches and outer chain cancellation removes abandoned entries. The six controlled-process checks include a real peer exiting with code 3, retrying in a fresh process, and replacing a deliberately changed baseline through a fresh first phase before verifying it. These process checks do not establish CAD acceptance or throughput.
