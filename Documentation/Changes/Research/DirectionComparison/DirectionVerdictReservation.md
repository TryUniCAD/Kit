# Verify settled direction evidence in the verdict publisher

Submit the exact candidate and its digest, the evaluation directory, the
private direction attestation and its digest, the `principal-boss-direction-4`
slot, and the owner exposure ledger. Use the existing [direction preflight
handoff](https://github.com/TryUniCAD/Kit/blob/1453f741b272b563f81454f3dde7aad00eed932c/Documentation/Changes/Research/DirectionComparison/DirectionPreflight.md) and [blind rule submission
commands](../Working/Rules/BlindRuleSubmission.md). The attestation digest
pins the handoff. The verifier binding in the candidate names the comparison
digest from that handoff.

The publisher reserves the exposure ledger with `BEGIN IMMEDIATE`. Direction
inventory and settlement checks use that connection during verdict application
and the immediate knowledge lookup. Exit 75 means another writer owns the
reservation. A fresh or cached verdict requires the same evidence checks.
Later lookups recheck the owner settlement, so a verdict loses eligibility
when its settlement disappears. Scalar submission still checks the sealed
verifier report, independent observations and exposure owners.

The patch uses the settled-report exporter from
[#856](https://github.com/TryUniCAD/Kit/pull/856) and the Python receipt and
provenance code from [#878](https://github.com/TryUniCAD/Kit/pull/878). It
preserves the frozen predictor bytes and the original digest requirements.
Re-freeze verifier inputs when their pinned dependency digests change. The
publisher accepts only the existing read-rule contract.

The private Windows process smoke on base `31dbd43b22` uses simulated capture
files and observations. It exercises twelve direction rows, writer contention,
fresh and cached verdicts, a separate lookup, and refusal after loss of
settlement. The scalar exercise uses two simulated cases and six observations
with the real report seal and ledger. This evidence covers publication and
replay mechanics only. Unseen CAD cases and original-part retries remain open.

## Legacy and renamed rules

Every blind evaluation needs a verifier binding and current admission. A historical blind record without one is held during lookup. Missing provenance cannot lower the checks while retaining a blind verdict. Disclosed evidence without a verifier can still use the disclosed path.

A synthetic command-line exercise removed verifier metadata from scalar and direction submissions and also changed the direction rule name. Both the gate and chain refused these blind submissions. The unbound disclosed control remained disclosed. See [stripped provenance](../../../Gotchas/Research/Automation/StrippedBlindProvenance.md).
