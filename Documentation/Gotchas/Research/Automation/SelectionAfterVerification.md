# Verification changes what a later selection can see

Rebuilding selection is useful before capture. Once the verifier reserves cases, those same inputs may no longer be selectable. A restart can therefore fail on a changed selection even when the previous verification completed normally. The existing verifier output and log also require exclusive creation.

Treat the final snapshot as the boundary. Inspect the sealed verdict in place and preserve incomplete evidence for the owner. Never recover an interrupted verification by discarding reservations.
