# Workflow upgrades need a trusted transition

## Expectation

A workflow that strengthens a scanner can run under the existing trusted PR
aggregate without changing the aggregate's security boundary.

## Observed behavior

The aggregate compares the accepted and candidate workflow blobs. A scanner
bundle upgrade changes the blob, so the existing verifier correctly refuses the
candidate before its checks can qualify the new workflow. A green check name is
not evidence that the trusted aggregate admitted the intended implementation.

## Workaround

Merge a separately reviewed trusted verifier before the target workflow upgrade.
For this transition, only the recorded PR head, exact workflow blobs, protected
policy objects and verified merge parents are eligible; the verifier still
requires full analysis. Refresh live refs and actual checks, retain the native
queue and review gates, and remove the temporary transition after rollout.
See [the operator record](../../../Reference/Operations/TrustedCodeqlTransition.md).
