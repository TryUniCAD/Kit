# Proposed source-only offset-plane grammar stage

Status: proposed; no production edits. The complete research walk now succeeds on the three original positive-offset A/E/B archives. This stage promotes only the exact source grammar. The dedicated neutral model and live public support-plane binding remain a later, separately reviewed stage.

## Exact production ownership requested

All paths below are under `src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/Saved/`:

1. New `PlaneSourceFields.py`: explicit `KSavedPlaneFields` declarations for `moFaceRefPlnData_c` and its embedded `moPlaneRef_w` offset-parent branch
2. New `PlaneSourceSchemas.py`: explicit `KSavedPlaneSchemas` with only `moFaceRefPlnData_c: (1,)`
3. Shared `SavedLayouts.py`: consumed imports and spreads of those two mappings; no changes to existing declarations, virtuals, anchor heads or other schema domains

The embedded record does not receive a runtime object-schema admission. `moPlaneDataRef_w` is not admitted. No native model, adapter, neutral definition, writer, global role or ordinary extrusion change is included.

## Exact domains and guards

Retain the existing original-container MO19000, format4, Config-0 and no-KitResolvedStream checks in `ReadNativeLink`. `GetLayoutMut` already refuses versions other than 19000. New layouts additionally use `SavedBodyRules` with an explicit refusal outside `resolved_saved_layout`; the new schema is merged only into the saved source vocabulary used by `ReadSource=True`.

The embedded offset-parent branch retains `KAnchorContext` and explicit refusal of `constraint_hinge` and `pattern_datum`. It reads `f58` as the actual component-reference node and **explicitly** refuses any concrete class other than `moCompRefPlane_c` before reading the wrapper tail. `NativeField("Node", ..., TypeValue=...)` alone does not enforce the target class in `ReadValueMut`; the existing sketch-anchor head's separate class test demonstrates the required boundary. Keep that existing sketch-anchor guard unchanged.

A nonzero optional plane-data-wrapper presence flag refuses. It does not silently drop the wrapper or admit the unqualified `moPlaneDataRef_w` body. Raw `fa0`, `fa4` and `fb4` remain typed integers. No public reversal, active-state or enum interpretation is inferred from them.

## Field program

`moFaceRefPlnData_c`, schema1, MO19000 source context:

| Order | Record/member | Read rule |
| --- | --- | --- |
| 1 | Common plane geometry | Existing `moRefPlnData_c.serializePlaneData` |
| 2 | `f90` | Embedded qualified offset-parent `moPlaneRef_w` branch |
| 3 | `f98` | Actual display-dimension node |
| 4 | `fa0` | i32, named native accessor `getDimFlip` |
| 5 | `fa4` | i32, meaning retained as unclassified |
| 6 | Optional `fa8` | i32 presence; refuse nonzero |
| 7 | `fb4` | i32, named native accessor `getPlaneRefIndex` |

Embedded plane wrapper:

| Order | Record/member | Read rule |
| --- | --- | --- |
| 1 | `f58` | Node, with actual `moCompRefPlane_c` class check |
| 2 | Generic wrapper tail | Existing `KRefWrapperTailFields`, without relaxing its existing sketch-anchor caller |
| 3 | `fb0`, `fb8`, `fc0`, `fc8` | Four f64 values |
| 4 | `fd0` | `mgPoint_c.restore` |
| 5 | `fe8` | `mgVector_c.restore` |
| 6 | `f100` | `mgXform_c.restore` |
| 7 | `f188` | `mgPoint_c.restore` |

The nonzero optional `fa8` branch and non-plane component targets remain explicitly unsupported. Other archive generations and schemas remain unsupported. Alternate constructors, signed/reversed semantic domains, face/edge/sketch-backed plane wrappers and held-out construction forms are not qualified by this stage.

## Matching-loader evidence

All RVAs below belong to `sldmodu.dll` SHA-256 `2201734ebe0106efde5a93e306067b4b5e2fdb0ba70bf38ce9a59242b283cb99`.

| RVA | Confirmed boundary |
| --- | --- |
| `0x112e7c0` | Face-plane serializer: common virtual plane data, inline wrapper, display and remaining scalar/presence fields |
| `0x1138930` | Existing common `serializePlaneData`, also actual virtual slot42 on this class |
| `0x1131fa0` | `moPlaneRef_w` serializer: inherited helper followed by point, normal, transform and point |
| `0x1136f50` | Wrapper helper: generic wrapper serializer, then four f64 values |
| `0x1134b50` | Existing generic wrapper serializer; the current saved anchor tail is reused, not broadened |
| `0x143b70` | `getOffsetDim`: reads pointer `f98` |
| `0x143b50` | `getDimFlip`: reads i32 `fa0` |
| `0x145160` | `getPlaneRef`: reads pointer `f90` |
| `0x159700` | `getPlaneRefIndex`: reads i32 `fb4` |

The private static listings remain on the PC. The packet contains independently authored scripts and sanitized member/call/RVA/hash facts only. The bounded branch walker follows the helper continuation rather than treating an unwind boundary as the end of the semantic routine.

## Research closure and exact ownership

[ClosedOwners.json](Evidence/ClosedOwners.json) binds the unchanged d38 SDK, the research grammar and the original native measurement hash. All three Config and Resolved graphs close and repeat deterministically. Each actual selected root follows:

`moRefPlane_c.f6f8 → moFaceRefPlnData_c.f90.f58 → moCompRefPlane_c.ff0.f00 → indexed principal plane`

The selected component aliases the actual Config root through its self unit component. Offset ownership follows:

`moFaceRefPlnData_c.f98 → display.f850[0] → handle.ff0 → ParallelPlaneDistanceDim_c.f28 → moLengthParameter_c`

The native dimension ID is 35, while the feature persistent ID is 36. These are distinct domains. Ownership comes from the actual source pointer chain, not equal IDs, the authored name or matching geometry. Source internal driving code0 agrees with independent public API driving code2. The live values are 0.015, 0.018000000000000002 and 0.015 m.

This is positive-offset source-owner evidence. The flags are `fa0=0`, `fa4=1`, `fb4=0`, absent `fa8`; their complete semantic interpretation and the negative domain remain open. Native capture/lifetime issues do not become source-grammar acceptance.

## Required stage verification

Before and after the proposed three-file promotion, run against all three **original PC-only archives**, pinning the accepted reader and every changed source file:

- Verify original CAD and independent native measurement hashes before and after
- Require complete parser reports, no missing/provisional schemas, complete cursor/roots/inherited aliases, deterministic graph digests identical to the frozen research result
- Report native byte-field counts and their typed/fixed-width classification; do not manufacture a semantic opaque count or call raw retained fields portable
- Read ordinary public SDK documents in both geometry modes and require byte-identical JSON against the same source baseline; public plane definition/binding must remain unchanged in this grammar stage
- Require actual cold-reader refusal and unchanged public writer refusals; marker-stripped neutral data must not acquire writer eligibility
- Retain the source-specific wrong component class/owner/schema/selector refusals through real whole-archive or graph-projection boundaries; no byte patching or CAD jobs
- Run relevant existing committed SOLIDWORKS rectangle, sketch, revolve, body-carrier and thin compatibility integration modules through their existing suite path

The private original corpus cannot be exported or silently added as optional CI coverage. Its revision-bound local PC process receipt remains distinct from committed-corpus CI coverage. No new lane, optional bypass, private credential forwarding, native acceptance or feature Done claim is proposed.
