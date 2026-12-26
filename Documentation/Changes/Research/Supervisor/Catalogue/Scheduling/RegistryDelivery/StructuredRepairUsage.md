# Record structured repair usage

The dispatcher reads provider logs with or without the Windows compatibility banner.
Existing text logs still use the legacy parser. No dispatcher option changes.

Emit a JSON line of type `repair.attempt.started` with a one-based attempt number,
`requested_model`, `selected_model` and `selected_effort`. Supply `observed_model`,
`observed_provider` and `observed_effort` only when reported. End each attempt with
`repair.attempt.finished`, its number and outcome. A first outcome of
`provider unavailable` permits a second attempt for the same request.

One `turn.completed` event per attempt supplies token counts. Pricing requires the
observed model, configured rates and input, cached input and output counts. A missing
observation leaves cost unknown even if the request names a priced model.
An interrupted attempt or ambiguous fallback leaves the call count unknown so the
gap budget retains its reservation. An explicit dirty-worktree refusal ends the
sequence after one call.

## Verification

A Windows process replay passed 16 fake executable scenarios in each log format.
It exercised fallback, pause, failure, missing usage and commit summary handling.
Persistence, recovery and summary pricing used synthetic rates. Four interrupted
or malformed streams retained both reserved calls. A complete fallback counted
two calls. These checks did not measure live charges or establish provider billing.
