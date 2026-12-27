# Writer bridge admission

`WriterAdmission.py` provides the callable for `RunWriterParentBridge.run_parent_sequence(..., admit=...)`. The module uses only the Python standard library. The caller owns the native authorization, desktop coordination, and trusted evidence throughout the run.

Leave the oracle mutex to the native child. The caller must protect the checkout, evidence and output directory for the whole sequence. This helper adds no native entry point.

## Set up the caller

1. Provision an owner-controlled SQLite file once with `initialize_ledger(absolute_path, allowance=N)`. The allowance counts committed dispatches across all plans in the ledger. A full writer sequence spends six. All participating processes must use the same local ledger outside sequence output directories, with its containing directory protected from modification by other users. Keep the database and SQLite journal together for recovery. Preserve the ledger across attempts and restarts.
2. Derive and retain the lowercase SHA-256 digest of the frozen owner plan before its first dispatch. Use that same digest for the plan across processes and output directories. Keep output paths and launch-generated values out of the plan identity.
3. Supply `expected_for_role(role)`, which obtains an `ExpectedDispatch` from owner-validated evidence. The request must be the exact canonical bytes, the target its exact absolute `Path`, and the decision pin the exact `path`, `sha256`, and `bytes` fields. The bridge creates the target and decision during the run, so the owner can derive these from validated retained evidence for the current role in the owner-bound output. The callback receives only the role. Treat the dispatch itself as the value being checked.
4. Supply `stop_requested()` and `check_freshness(plan_sha256, role)`. The stop callback must return exactly `False`. The freshness callback must return exactly `True` after checking the current owner evidence against the frozen plan and role. Keep callbacks bounded and let the admission context manage its own SQLite transaction.

Create one callable for one bridge invocation. Pass the same absolute output path to the callable factory and the bridge.

```python
from WriterAdmission import make_admission

admit = make_admission(
    ledger_path=owner_ledger,
    plan_sha256=frozen_plan_sha256,
    output=output,
    expected_for_role=owner_expected_for_role,
    stop_requested=owner_stop_requested,
    check_freshness=owner_check_freshness,
)
```

The context matches the dispatch against the independent expectations and commits the role claim and allowance charge before yielding the original dispatch object. A normally returned role allows the next role in the same caller session. An interrupted or failed context keeps its charge and blocks continuation. The same plan digest cannot start in a different directory once its first charge commits. `AdmissionRefused` reports a failed gate. The ledger’s `returned` field records normal exit from the admission context. CAD acceptance requires the caller’s separate measured evidence.

The admission checks stop state and freshness before committing the charge. The [parent bridge checks stop state again](WriterInvocationStop.md) just before calling the observer. The caller still owns native revocation.

## Synthetic subprocess smoke

```powershell
python -B "re/tooling/sw2026/CheckWriterAdmission.py"
```

The smoke creates and removes its own temporary ledgers. It covers exact dispatch binding, missing-ledger refusal, stop and freshness failures, six ordered roles, same-plan races across output directories, last-slot races across plans, and charge retention after both a context failure and a hard process exit.

The Windows Python 3.14 smoke passed using temporary SQLite stores and synthetic processes. The observations were simulated. See [the bridge](WriterParentBridge.md) for the execution boundary.

[Derive the expected dispatch](WriterOwnerExpectations.md) from the frozen input and retained decisions.

When the frozen phase-input digest is the owner plan identity, [reconcile all six charges](WriterChargeReconciliation.md) against the completed journal before review.
