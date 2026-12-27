# Dispatch a six-phase sequence through the observer parent

Call `RunWriterParentBridge.run_parent_sequence(phase_inputs, phase_sha256, output, root=checkout, admit=owner_context)` from the trusted owner. Prepare the inputs against this checkout's observer first. Use a new output directory. The resolved root must match the checkout containing the bridge. There is no default admission provider or command-line launcher.

The context receives a frozen dispatch with role, target, canonical request bytes and a read-only decision pin. Yield the same object only after rechecking authorization, input and executable pins, stop state, duplicate claims and durable allowance. Keep exclusive control of the target until context exit. Leave the oracle mutex to the child. Protect the checkout and sequence directory throughout the run.

The bridge rechecks the decision and start event inside the context. The parent records process custody. The context remains active through validation of that custody and publication of the phase completion. The last dispatch is named `FinalControl` and uses the original `ControlAfter` request. Retain the final journal digest independently. Owner review and native write verification remain pending.

An unmatched start can indicate refusal, interruption or worker failure. Reconcile against independent owner accounting before another attempt. See [dispatch accounting](../../../../Gotchas/Research/Encoder/Dispatch/DispatchStartBeforeAdmission.md).

## Verification

A synthetic Windows subprocess exercise used six fixture workers and the real parent custody checks. Each context saw its completed journal record before exit. A different existing checkout root was rejected before output creation. Denied and stale grants, changed decisions and starts, occupied directories and worker failure stopped the sequence. No CAD application ran.

The bridge requires its final decision check to finish even if the admission context handles an exception. A synthetic context suppressed a forced failure in that check. The bridge stopped before launching another worker. A completion journal entry alone cannot establish that the sequence returned successfully.

See [durable dispatch accounting](WriterDispatchAccounting.md) for the shared ledger and callback contract.
