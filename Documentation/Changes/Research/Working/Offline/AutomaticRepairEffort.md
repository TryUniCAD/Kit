# Choose repair effort within owner limits

AUTO-08 belongs to Codex after #1052. The existing pinned gap repair
configuration can opt in by adding the following object and one standalone
"{effort}" argument in agent_command where the provider expects its level.

~~~json
{"effort_policy":{"authorized":true,"max_units":24,"units":{"low":1,"medium":2,"high":4}}}
~~~

Only listed levels are authorized. Single-source tool repair starts at low.
Reader work and multiple distinct sources each raise the minimum by a level.
Each prior failed attempt raises it again through high. The cheapest eligible
level must fit both the call limit and two calls at its unit rate. These
are owner-defined weights, not billing estimates. Missing usage keeps the
reservation. Legacy calls count at the highest configured rate. The budget
records the selected level, input count, attempt and units.

The supervisor passes the trusted settings SHA-256 to the worker. Direct
invocations with a policy require --config-sha256. The provider must support
the requested level. Queue configuration without the policy keeps the prior
command. Source review followed selection through dispatch and settlement.
No provider or local tests ran. Escalation evidence remains pending.
