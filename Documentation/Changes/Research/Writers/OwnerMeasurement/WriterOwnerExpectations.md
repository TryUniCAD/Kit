# Offline writer owner expectations

Import `OwnerExpectations.py` from the trusted checkout with its `re/tooling/sw2026`, `re/automation`, and SDK on the module path. Use one binding per fresh sequence and keep the sequence output under the caller’s control.

```python
from OwnerExpectations import bind_expectations
from WriterAdmission import make_admission

owner = bind_expectations(
    phase_inputs=authorized_phase_inputs_directory,
    phase_sha256=independently_frozen_phase_inputs_sha256,
    output=authorized_fresh_output,
)
admit = make_admission(
    ledger_path=existing_owner_ledger,
    plan_sha256=owner.phase_sha256,
    output=owner.output,
    expected_for_role=owner.expected_for_role,
    check_freshness=owner.check_freshness,
    stop_requested=owner_stop_requested,
)
```

The digest covers the exact bytes of `PhaseInputs.json`. Supply the owner’s previously frozen digest, an absolute phase inputs directory, and an absolute unused output path with an existing parent directory. The caller supplies the existing ledger, explicit stop policy and native authorization. Keep one stable phase input digest across retries of this plan. Repackaging or changing the input identity requires separate owner reconciliation. The three bound values on `owner` are the inputs for the corresponding parent bridge. The callback reads local artifacts and returns an expectation. Ledger accounting and observer execution remain with the caller’s bridge and admission context.

The callback discovers a single target for each required role in the authorized output and uses the prior worker records to replay the actual selector. It verifies every `Decision.json` through the current decision against the reconstructed chain, then derives the canonical request and full decision pin. Reopen uses the selector’s verified handoff and saved derivative. Final control has its own target and decision, with the same worker request as `ControlAfter`. The freshness callback repeats the reconstruction before ledger commit. The contract assumes a private, single-writer output directory throughout the sequence.

## Synthetic exercise

Run on Windows with Python 3.14 and the pinned Kit source available locally.

```powershell
python -B "re/tooling/sw2026/CheckWriterExpectations.py" C:/path/to/pinned/Kit
```

The exercise uses marker files and redirects the observer launch to a synthetic Python child. The real parent bridge, selector, custody checks, and SQLite admission run for all six roles. The exercise checks retained decision history, the dynamic reopen handoff, final control, and failure before charge or launch for mismatched evidence. The expected terminal outcome is pending owner review. All records from the exercise are synthetic and provide no CAD acceptance evidence.
