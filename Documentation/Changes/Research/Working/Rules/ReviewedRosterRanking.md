# Reviewed rule roster pins in gap ranking

Opt-in working runs with `reader.reviewed_rules` bind gap ranking and experiment
selection to the reviewed rule roster recorded in `Documents.json`. The ranking
command verifies the current roster and holds the reviewed rules stable while it
publishes. Every strict part must have a reviewed-read receipt whose roster and
source hashes match the run. Both `Ranking.json` and `Selection.json` carry
`reviewed_roster_sha256`. Runs without the opt-in retain their previous artifact
shape and behavior.

Callers of `GapRanking.Rank` can supply the optional roster hash to enforce the
same strict-part receipt checks. The caller must independently verify and hold
the roster through publication. These research rankings do not establish native
acceptance or authorize capture.

Verification: an offline synthetic process smoke exercised pinned and legacy
rankings and refused missing receipts, changed roster hashes, wrong source hashes,
and malformed roster pins. It did not run native CAD or use live or held-out files.
