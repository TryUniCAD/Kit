# Bind only the fallback builder used by a gap

AUTO-3b belongs to Codex and follows #1060. It covers duplicate suppression
for the [outstanding routes](OutstandingExperiments.md) added in #1049.

Only a missing primitive without a ranked recipe or candidate controls
uses the owner mapping. Editing that mapping for other roots leaves their
request IDs and training returns intact. A change to the queue designer
itself still invalidates outstanding requests under the existing pin policy.

The process scenario in CheckExperimentQueue.py uses completed worker reports,
a four-case allowance and the registry charge ledger. It asks for two paired
requests and checks training-only returns, restart and reassignment. It
requires a separate checkout with registry intake, such as #974 at 5b336d9f6a.
The native batch and decisions in this scenario are synthetic.

Source review followed the worker status, request identity, registry admission
and roster path. No local tests or CI ran. Exit evidence still requires a
recorded return for both routes. A published request alone is insufficient.
