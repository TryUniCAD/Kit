# Submit an existing blind rule for intake

Use the [blind rule submission command](../../../../../re/automation/InferenceGrid/Authoring/Independent/SubmitBlindRule.py)
after the evidence owner has completed and pinned a blind evaluation.
Supply the owner's existing candidate record and its independently recorded SHA-256.
The record must meet the [rule gate contract](../RulePromotionGate.md), including exact reader and evaluation pins.
Put the pinned evaluations in the directory named by their references.
Use the same private, durable rule-chain store across attempts to preserve gate history.

```sh
python -B re/automation/InferenceGrid/Authoring/Independent/SubmitBlindRule.py \
  --record /path/to/owner/Knowledge.json \
  --record-sha256 "$OWNER_KNOWLEDGE_SHA256" \
  --evaluations /path/to/owner/evaluations \
  --store /path/to/rule-chain \
  --report /path/to/owner/VerifierOrAttestation.json \
  --report-sha256 "$OWNER_REPORT_SHA256" \
  --slot "$OWNER_RULE_SLOT" \
  --exposure-store /path/to/owner/Exposure.sqlite3
```

The command requires at least one pinned validation evaluation.
Each validation evaluation must declare `blind` and name the same rule and reader revision.
Every blind validation requires a verifier binding and current owner admission.
Missing bindings or admission hold the submission, including historical records.
The existing chain evaluates the evidence and updates the store under its normal policy.
The command consumes existing evidence. The owner remains responsible for cohort custody.

| Exit | JSON status | Result |
| ---- | ----------- | ------ |
| 0 | `ready_for_intake` | Blind lookup returned the exact candidate and the reviewed roster contains it |
| 2 | `contradicted` | The gate found a contradiction |
| 3 | `held` | Preflight, the chain, or the roster refused the candidate |

A ready result includes the exact knowledge identity, reviewed binding, and roster digest.
A hold includes its stage and reasons.
Keep this output with the private rule store because diagnostics can identify evidence.
Readiness describes the roster at the time of the check.
Intake rechecks the roster through its [existing opt-in configuration](ReviewedRuleIntakeWake.md).
Reader application, gap repair, and native acceptance require separate evidence.

## Check a verifier-backed evaluation

For scalar evidence, retain an observation-version 1 report from `IndependentRules.py verify`.
Use reviewed blind custody and the same reader revision, field names, and units.
Each validation evaluation must contain a `verifier` object.
For scalar evidence, set `report_sha256` to the report hash, `slot` to the qualified slot,
and `rule` to its frozen rule hash.
Pin the resulting evaluation bytes in the owner record.

For direction evidence, use the [owner direction attestation](../../DirectionComparison/DirectionPreflight.md)
and its exact digest as the report and report digest.
Use slot `principal-boss-direction-4` and the owner exposure ledger.
The evaluation binding names the comparison digest from the attestation handoff,
not the attestation digest.
The owner must retain the original unadmitted export and establish settlement.

```sh
python -B re/automation/InferenceGrid/Authoring/Independent/PreflightBlindRule.py \
  --record /path/to/owner/Knowledge.json \
  --record-sha256 "$OWNER_KNOWLEDGE_SHA256" \
  --evaluations /path/to/owner/evaluations \
  --report /path/to/owner/Verifier.json \
  --report-sha256 "$OWNER_VERIFIER_SHA256" \
  --exposure-store /path/to/owner/Exposure.sqlite3 \
  --slot "$OWNER_RULE_SLOT"
```

Exit 0 reports `ready_for_submission` for the pinned inputs.
Supply the same report, digest, slot, and exposure store to the submission command.
It repeats the [completion check](BlindAdmissionHistory.md) before calling the chain.
The scalar report and direction attestation have different prerequisites.
Disclosed evidence uses a separate path and cannot establish blind eligibility.
Exit 3 reports `held` and gives the reason.
Resolve missing or changed evidence with the evidence owner before submission.
Keep the report and preflight output private because they can identify evidence.

For scalar evidence, the verifier's disjointness checks cover its frozen worker.
The owner must establish blind custody and the candidate's relationship to that frozen rule.
The preflight emits a readiness result without writing evaluations or opening the rule-chain store.

## Verification

A Windows Python 3.14 process smoke exercised the real chain, gate, store, and roster with temporary synthetic evidence.
The source-condition reader used synthetic observations.
The smoke verified readiness for the exact identity, stable retry, a missing reviewed binding, and explicit gate holds and contradictions.
It also verified that a wrong record pin, training-only evidence, disclosed evidence, mixed validation, and changed evaluation bytes left the store unopened.

For unattended submission of owner-pinned rows, see [blind intake](BlindIntake.md).
