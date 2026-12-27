# Retained control preflight holds

The gap experiment selector now reports `retained_held` for a recipe when its
retained-control preflight cannot read or validate a receipt, measurement or
archive. The reason includes the preflight failure. The selector continues to
consider other gaps, but does not replace the suspect controls with a new
capture proposal. Existing receipt, measurement, archive and health checks
remain in force. A global exposure hold still prevents executable proposals
from entering capture batches.

This applies when the existing gap selector evaluates a recipe; it adds no
capture authorization or repair of the retained evidence. An operator must
resolve the reported evidence failure before relying on that recipe.

An offline process smoke at this change's revision used the real selector and
synthetic receipts. A malformed receipt produced `retained_held`, an
independent shell recipe remained `executable`, and an independent tool repair
remained selectable. Repeating with a synthetic global exposure hold changed
the shell decision to `exposure_held` and produced no capture batches. A
separate synthetic measurement hash mismatch was held without a capture
fallback. No live state, held-out files, CAD runtime or model calls were used.
Native acceptance is not established.
