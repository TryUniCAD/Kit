# Telemetry failure cancels document return

Expected: after a successful native open, its caller receives and owns the returned document, including its cleanup.

Actual: a failing telemetry append in `finally` cancels the pending successful return. The caller never receives the document. The original implementation propagated the logging error but left that successful open without its caller-owned cleanup path. PR 493 review identified this concrete ownership gap before merging.

The emitter now accepts an explicit cleanup action for a successfully opened document. On logging failure it checks the document identity and closes it before propagating the logging failure. If cleanup also fails, both failures remain visible. A failed open already performs its own cleanup, so the emitter does not repeat it when a primary operation error exists.

The real-process telemetry proof exercises successful-open cleanup, no double cleanup after a failed open, and preservation of both cleanup and logging errors, alongside concurrent record ordering and truncated-tail refusal. It compiles the complete source without starting CAD. Native application cleanup acceptance remains a separate boundary.
