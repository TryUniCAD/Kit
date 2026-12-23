# SOLIDWORKS native semantic projection

Native verification now compares the SDK and SOLIDWORKS API through one explicit representation boundary.
It resolves archive class names and display labels to API feature types.
The ordered operational tree retains principal planes, origin, sketches, authored features, names and suppression states.
Known stock document folders and presentation records remain outside that operational graph.
Unknown feature types still fail verification.

Sketch comparison represents line endpoints as points in both inventories.
Decoded external origin references remain constraint operands rather than local sketch entities.
Validated inferred endpoint joins represent shared topology, not additional authored relations.
Synthetic joins must be adjacent distinct endpoints of an actual closed profile, driving, unsuppressed, unparameterized and without authored provenance.
Endpoint aliases require typed point provenance, marker identity and corroborating line incidence.
Invalid inferred joins, missing points, duplicate geometric identities and changed operands still fail.
Ordered constraint operands remain ordered.
Line geometry permits reversed endpoint enumeration inside nested operands.

An extrusion with an implicit direction uses its bound sketch support normal and its reversal flag.
A missing sketch or support retains a diagnostic.
The ordinary writer already defines this implicit direction in its supported neutral input contract.

Use the existing research reader commands and `api compare solidworks` command.
No production writer, CLI option or acceptance flag changes.
Offline comparison never establishes live native acceptance.

Native-saved rectangle readback now seeds the existing profile reader from a complete typed configuration graph.
This handles saved scene variants without relaxing the configuration grammar or alias counter checks.
Unsupported or incomplete graphs retain the existing fallback.
Recovered typed profiles restore origin references, distance operands, base-boss intent and active body association together.
Exact scalar ownership remains required.
Millimetre scalar corroboration permits one floating conversion step between the same metre value and its public decimal projection.

Native-saved polygon readback selects saved feature layouts independently of the actual manager suffix.
Suffix-free body association still requires complete typed graphs, exact boss-output and atom ownership, owned kernel identity attributes, and complete prism boundary agreement.
A present `BODY_MATCH` remains mandatory to match its archive words.
An empty keyword Sheet-Metal Master is configuration metadata only after proving its direct typed owner and zero body count, retaining its exact configuration span.
Authored folders and unproven sheet-metal rows remain observable failures.
See [the saved-layout gotcha](../../../Gotchas/Conversion/Solidworks/Inspection/SavedResolvedLayoutDiffersFromManagerSuffix.md) and its recorded evidence.

## Verification

The original campaign measured P03 and two seven-line polygon candidates on SOLIDWORKS executable build `34.4.1.1011`.
All three recorded rebuilt observations now compare with zero semantic gaps using the corrected projection.
All three retained vendor-saved edits also compare with zero semantic gaps after the production reader repair.
The final licensed batch at code revision `7032f9d7d5766b4a5d86235fcab8a06cd585e325` passed all three source cases, five independent dimension edits and fresh reopen cycles, with healthy before/after controls, unchanged SDK sources and zero semantic gaps.
Independent polygon calculations matched the measured 7316.96 and 9166.88 cubic millimetre volumes, centroids and 9/21/14 face/edge/vertex counts.
All 56 distinct process regressions passed across the initial and repaired fixture reruns.
The later test-only revision corrects the malformed-master negative fixture and leaves every native-tested Python source unchanged.
[Native report](../../../../re/solidworks/measurements/2026/AutomationSemantics/Acceptance703/NativeVerification.json), [writer calculations](../../../../re/solidworks/measurements/2026/AutomationSemantics/Acceptance703/IndependentWriterChecks.json) and [process outcomes](../../../../re/solidworks/measurements/2026/AutomationSemantics/Acceptance703/ProcessResults.json) retain the revision and hashes.
Attached writer measurement receipts remain research observations; their qualification and SDK publication flags remain pending.
The process regression fixtures retain their measured input hashes and original observation digests.
Regression cases cover real decoding, installed CLI comparison and deliberately damaged observations.
Full cross-format preservation, broader features and merge-group acceptance remain separate requirements.

Task `SolidWorksNativeSemanticRepair` belongs to Codex `/root` on `codex/solidworks-native-semantics`.
The owning claim is in [planning links](../../../Planning/Links.json).
The exit requires revision-bound native reruns, process regressions and the configured PR gates.
Native project synchronization is pending because its connector is unavailable.

See [the representation gotcha](../../../Gotchas/Research/Workers/Verification/SolidWorksRepresentationDialects.md).
