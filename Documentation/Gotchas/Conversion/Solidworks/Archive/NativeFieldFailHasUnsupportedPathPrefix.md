# Native field refusals include the unsupported-path prefix

## Expectation

A negative source-grammar check may expect a `NativeField("Fail", reason)` declaration to raise `BodyUnsupported` with only its declared reason.

## Actual behavior

`KReadActions` has no separate `Fail` handler. `ReadFieldsMut` therefore raises `BodyUnsupported` with `unsupported SOLIDWORKS native field path` before the declaration's name. The offset-parent guard correctly refused all three intended graph contradictions, but a verifier that expected the bare reason reported a failure.

## Required verification

Preserve the existing dispatcher. Verify the exact `BodyUnsupported` type and the prefixed reason hash, the actual owning schema and field path, and exactly one intended graph mutation. Require original source and input hashes to remain unchanged. An arbitrary `ValueError` or unrelated refusal is insufficient.

[The source-grammar stage](../../../../../re/CadCampaign20261204/SolidWorksOffsetPlaneSemantics/Production/) retains the failed verifier, explicit-whitelist diagnosis and corrected process verification. Only identifiers, counters, hashes and preservation flags leave the private PC. The check changes do not relax grammar admission.
