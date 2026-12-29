# Independent circle replay

From a clean reader checkout run the [counted circle verifier](CountedArcProfiles.md)
with both additional arguments. Use the trusted validation hash from the cohort
owner and the verifier revision in the [receipt](../../../../../re/automation/Acceptance/CountedArc/Independent.json).

```sh
python -B re/automation/Acceptance/CountedArc/Verify.py --verifier VERIFIER --store EXPOSURE_DB --baseline FROZEN_ID --output NEW_REPORT --validation Validation.json --validation-sha256 TRUSTED_SHA256
```

The command checks discovery and qualification in one process. It verifies
that each hole case exercises the counted arc path, checks disjoint exposure
tokens, replays the registered rule twice per save and verifies ledger ownership
again before writing. Without both options the original discovery-only invocation
remains available. Supplying only one option fails.

The measured run preserved all 428 discovery results and reproduced ten
separate hole saves across two cases, eight using counted arcs. An altered
validation report and a repeated case with a recomputed report hash both
failed without output. These cases are independent of the discovery roster.
They reuse existing qualification evidence and add no newly qualified registry
slots. No independent extrusion or production conversion claim follows.
