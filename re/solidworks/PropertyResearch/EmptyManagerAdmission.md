# Empty advanced property manager admission

Task `B04-SW2026-PARTPROPS-EMPTY`, owned by the Sol 6.1 repair agent in the isolated `codex/solidworks-empty-property-owner` branch. This is a bounded decoder repair under `sw:family:document:document-properties`. The existing project item is `PVTI_lADOFJcHKs4BtfoKzhMcU2Q`. PR #554 owns investigator acquisition and retry behavior; this repair does not replace it. PR #121 owns the broader property grammar and native construction research.

Delivery is [PR #560](https://github.com/TryUniCAD/Kit/pull/560). The exact tested implementation commit is `a1ae7d408802ad489126581c37453209d33cdebe`. A later documentation synchronization commit does not replace that rollout commit. Full requested-roster outcome remains `fix_unverified` because six reserved captures lack qualification.

## Caught guard — confirmed observation

At runtime revision `81742db6f3a67087ad644d4d8f45a11f25377812`, `EmptyPropOwner` is thrown only after the modern scalar-only admission tuple fails and `CheckEmptyProps` succeeds. The parsed graph is not absent or empty because of a decode failure. It contains a root, a key-zero container, an actual file owner and an actual cut-list owner. The two file property pointers are null and both cut-list collections are empty. The keyed manager row counts an owner, not a text value.

The authenticated acquisition receipt is `19478c4a1c842a1a56bf2de0dbc3ebb2fce939e6ec3964c6087098c3281216a2`. Its underlying guard evidence is `2861a29f8a037f2873836c911ed02b44aed19c77c0db94765308d316c1a9a7a6`, with semantic receipt `a0e06d2066ed3ecd74d07da6bf4729f19ce1a14715dd1e297863851a77161c3b`. The original retry is `4d063ce1420b1c03828408f449b6a1b44fe9e50afc0e90be0f5f81db0970051a` and staged no patch. The approved source receipt `030951d953b3eee26a270f4959e608e7bf8b701ed8ee2e24b46caa0e015ee9a7` concerns the previously approved extrusion module, not independent property semantics.

## Format rule — existing loader and corpus evidence

The [recorded loader study](../../../Documentation/Changes/Research/Writers/SolidWorks/Metadata/SolidWorksPartSidecars.md) binds SOLIDWORKS `34.4.1.1011`, model module SHA-256 `2201734ebe0106efde5a93e306067b4b5e2fdb0ba70bf38ce9a59242b283cb99`. Its manager serializer is at RVA `0x161e10`, container serializer at `0x1614e0`, file serializer at `0x1612e0`, and cut-list serializer at `0x1627b0`. The architecture word is separate from the keyed owner count. The file object stores two property-list pointers. The cut-list object stores two counted maps. Empty lists provide the structural absence proof.

The [PR #121 property record](https://github.com/TryUniCAD/Kit/blob/c0a401a607759fb0c2589647c2a22af65ebb7ce1/re/solidworks/records/PartEmptyAdvancedProperties2026.md) already documents this admission rule and its production dependency implementation. Its [six-process receipt](https://github.com/TryUniCAD/Kit/blob/c0a401a607759fb0c2589647c2a22af65ebb7ce1/re/solidworks/measurements/2026/SdkPartPropertyManagerRead01.json) reports exact manager round trips, four empty advanced sources, a compatible source and a populated refusal. These are existing evidence, not measurements newly performed by this repair.

The bounded rule requires the complete stream, actual schema-one owners, sentinel `-1`, architecture state `1`, one actual key-zero row, null file lists, empty cut-list maps, null extra owner, zero container policy and zero final manager flag. The compatible zero-row profile remains accepted. This repair does not admit a null cut-list owner, arbitrary advanced properties, unknown classes, nonzero policies or trailing bytes. Production admission uses parsed fields, never a case hash, stream length, captured table or donor payload.

Confidence: **confirmed** for the existing field grammar and structural emptiness rule; independent qualification of the entire requested eight-case roster remains separate.

## Correlation and unresolved attribution

The existing property streams agree across unrelated recorded parts. That agreement supports the field interpretation but does not independently prove a loader rule. The earlier P04 nonempty-property refusal has not been linked to move-body failures. No move-body repair is claimed.

## Separate static allowance

The prior 24-action allowance remains exhausted and unchanged. The user authorized a separate property-specific allowance. This repair made one new REA `6.7.0` decompilation request against the above model-module digest, using Ghidra `12.1.2`. The provider timed out during default analysis at 330,000 ms. It produced no function evidence or field-tracing proof. Its private diagnostic is retained by the local evidence holder. No model transport call, native launch or old-ledger rewrite was performed by this agent.

## Deterministic qualification boundary

[CheckEmptyManagerReplay.py](CheckEmptyManagerReplay.py) uses the existing capture custody validator, native report binder, isolated framed replay worker and deterministic native-witness comparison. Original controls remain private and are never copied into this repository. Validation selects only the already disclosed guard case and reserved cases with `native_verified: true`. It records the six reserved cases that lack that qualification rather than bypassing admission. Historical retained catalogue metadata supplied no qualified replacements for those six identities.

The qualified subset is replayed without CAD or network access on the exact runtime revision plus the bounded source replacements. The comparison permits only the new literal property bags, property status, removal of the obsolete property diagnostic and the derived semantic fingerprint. All other source semantics, including saved summary/configuration provenance, and every previously matched independent native measurement must remain equal.

The ordinary Windows bind-mounted SDK import exceeded the existing worker's frame deadline before returning a document. The optional `--native-volumes` preparation copies only pinned SDK sources to new task-owned Docker volumes and checks every file digest. Both sides use relative POSIX string ordering. The existing worker still runs with its original timeout, network isolation, read-only source mount, unprivileged user and process restrictions. This changes source placement, not decoder bytes or the acceptance checks. No vendor application or binary enters these volumes.

The public regression selection passed **65 cases in 180.49 seconds** on Python 3.14. It includes all property cases and the standalone-circle workflows. Unsupported modern managers retain their previous public diagnostic. Refusal controls now set an unsupported native linkage flag instead of treating a genuinely empty manager as unsupported. The donor-replay policy scan reports no recorded payloads in 4,842 production files.

The [sealed replay receipt](EmptyManagerReplay.json) resolves the guard in all **23 evaluated archives**: eight discovery archives and 15 archives from two qualified withheld cases. All **649 native measurement matches** and every compared unrelated neutral field remain present. The requested eight-case roster remains incomplete because six reserved cases have no independently qualified capture in the retained catalogue. The receipt binds exact production source hashes over runtime `81742db6f3a67087ad644d4d8f45a11f25377812`; the public 65-case suite runs the main-target source. The [self-review record](SelfReview.json) records the separate P1/P2 pass and its limits.

The unchanged trusted generator at main `218701b09e38ac8832d59273a0183dc17b3a5c55` reproduces both original and proposed planning outputs. All remaining inputs and generator dependencies are unchanged. The retained local reconstruction receipt records before/after hashes; the original research inputs came from exact Git blobs because archive export excludes them.

CAD acceptance: **not established**. This decoder repair emits no native CAD file and claims no new feature family, editable conversion or vendor measurement. Full eight-case coverage, current-head remote CI, configured approval and merge-group acceptance remain explicit gates.
