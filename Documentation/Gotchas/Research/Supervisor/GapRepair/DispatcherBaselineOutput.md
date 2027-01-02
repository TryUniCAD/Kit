# Dispatcher baseline output changes the isolated repair manifest

The handoff binds the exported ticket and input files before dispatch.
The dispatcher also writes `Repairs/ReaderBaselineCache.sqlite3` during
verification. Counting that output as an input made collection reject a
verified proposal with `isolated repair manifest changed`.

Recognize that exact file in the existing dispatcher output list. Keep the
ticket hash, redirect checks and comparison of all other inputs intact.

The Windows [dispatcher process check](../../../../../re/automation/InferenceGrid/Authoring/Independent/CheckGapModelRepair.py)
reproduced the refusal with its local fake provider. After the change, the
success and budget cases passed. A proposal still requires replay, and a
spent budget starts no further call.
