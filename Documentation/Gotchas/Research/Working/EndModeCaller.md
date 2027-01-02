# The end mode helper has no operation context

A search for an inline native fallback misses the first end in BuildExtrude.
ReadEndMode takes only the code. Apply the guarded mapping at its caller,
only when the helper returns the exact unresolved token. The secondary end
also has a separate None branch that must remain intact.
