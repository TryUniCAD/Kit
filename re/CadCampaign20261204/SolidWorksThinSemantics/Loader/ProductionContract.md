# Proposed production promotion contract

This is a proposal, not a production change or a file claim. Root must allocate the shared paths before implementation. The research closure establishes source ownership and geometry for the observed 40 discovery files; it does not qualify generic thin extrusion.

## First bounded delivery: typed source grammar

Promote the exact local-context rules into the existing registry. Use schema 1 and MO19000 only, with the current version and transform refusals retained.

| Existing production path under `src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/` | Proposed change                                                                                                                                                                                   |
| ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Saved/SavedLayouts.py`                                                                           | source-only `moThinSpec_c` member order and `moExtruThin_c` ordinary base plus owned ThinSpec and optional three-u32 collection; admit the seven measured schema-1 classes in the source registry |
| `SketchFields.py`                                                                                 | existing `val_g2` counted roster reads actual `sgValG2Dim` nodes only on the source context; add measured `sgPntPntDist` grammar with the nonzero-transform refusal                               |
| `DimensionFields.py`                                                                              | exact proven `ThreeDRadiusDim_c` layout, source context only                                                                                                                                      |
| `Saved/SavedDimFields.py`                                                                         | exact proven ValG2 handle layout beside the existing radial handle                                                                                                                                |
| `Saved/SavedRefFields.py`                                                                         | add the two measured thin surface identity layouts beside existing simple/end-face representations                                                                                                |
| `ResolvedVirtuals.py`                                                                             | add only the four observed thin feature slots matching ordinary extrusion; this table also drives root-feature indexing                                                                           |

The seven classes are `moThinSpec_c`, `moExtruThin_c`, `moThinOffsetSurfIdRep_c`, `moThinClosingSurfIdRep_c`, `sgPntPntDist`, `moSkDimHandleValG2_c` and `ThreeDRadiusDim_c`. Keep new admission restricted to `ReadSource=True`: this packet did not measure cold-writer layouts. Do not copy the research override into the general cold grammar. Existing source-context branching can retain the legacy `val_g2` refusal outside that domain. No duplicate registry module is needed.

The public complete graph read must retain the inherited configuration/object/class map, every root, every actual source span, all typed display-array values and end-of-stream closure. Add full original-archive integration cases for all 40 files and real-archive contradictory owner/selector cases. An independent subtree that ignores unknown roots is not equivalent.

This grammar delivery can retain all unclassified source fields without assigning intent to them. It must not lift the legacy rectangle/sketch-state or ordinary extrusion qualifications.

## Second bounded delivery: faithful thin intent and open profile

The existing neutral `ExtrudeFeature` lacks thin-wall controls. An ordinary extrusion with copied metadata cannot represent this operation. Add one explicit thin-wall contract, rather than overloading axial `symmetric`, axial `second_length` or shell semantics.

Proposed ownership:

| Production path                                                                    | Proposed responsibility                                                                                                          |
| ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `src/interchange/Features/ExtrudeThin.py` (new)                                    | immutable wall specification containing mode and both `ParameterValue` controls; no inferred activity booleans                   |
| `src/interchange/Features/FeatureExtrude.py`                                       | optional typed wall specification, default absent for existing ordinary extrusion                                                |
| `src/convert/adapters/solidworks/Core/TypedResolved/ReadThin.py` (new)             | exact ThinSpec/end/profile owner proofs, independent live D1/D5/D6 chains and raw ancillary values                               |
| `src/convert/adapters/solidworks/Core/TypedResolved/ThinOwner.py` (new)            | qualified owner record for the three source parameters, actual mode and unclassified source fields                               |
| `src/convert/adapters/solidworks/Core/TypedResolved/Lines/ReadThinLine.py` (new)   | actual open line, two local endpoints, external Origin proxy, one distance, one horizontal/vertical relation and one coincidence |
| `src/convert/adapters/solidworks/Core/TypedResolved/Lines/ThinLineSketch.py` (new) | neutral open profile and exactly the three saved constraints; no invented closure or rectangle constraints                       |
| `src/convert/adapters/solidworks/Core/TypedResolved/WithTypedNative.py`            | exact class dispatch into the thin owner/profile path, preserving ordinary dispatch                                              |
| `src/convert/adapters/solidworks/Core/Native.py` and `Core/Adapter.py`             | retained thin owner and public projection; coordinate root's current ownership before edits                                      |

Use the existing `ReadDepthOwner` for positive live D1. A separate bounded wall-control reader should preserve nonnegative D6 without weakening the positive-depth contract. Both thickness parameters must remain referenced as real owned parameters. A zero value, a missing enumerated display dimension or a stale display cache must not erase D6.

The supported observed profile is one local straight line starting at its actual referenced Origin. Bind handles in raw roster index space, then obtain native identities. Require unique actual endpoints, actual local handles, observed dimension/constraint ownership and flags, exact parameter geometry, current-part component alias and the real Origin feature. The four basis-yz files carry vertical relation type 5 and a local +y line. Preserve those values. The remaining files carry horizontal type 4 and a local +x line. Do not infer the relation from a filename or world orientation.

Keep raw sketch state words distinct from native API solver status. A dedicated open-line path must have its own measured domain; it must not change the existing state-5/9 closed rectangle guard to accept every state-2 sketch. Preserve the observed line flag 68 without globally admitting it for unrelated closed-loop readers.

## Third bounded delivery: source-owned body and generative geometry

The SDK currently decodes physical geometry but does not bind this thin output to a semantic design body. Prove that binding before assigning `design_body_id` or claiming semantic reconstruction.

Reuse existing `ReadMgrAtom`, `ReadOutputAtom`, `ReadWorldBody`, `CheckBodyTags`, `ReadBodyFaces`, history, graph and attribute checks. The research path proves, in all 40 archives:

- the feature's sole output atom aliases the actual configured atom
- atom producer and modifier identify the actual thin feature
- `ATOM_ID_2001`, `LAST_BODY_MODIFYING_FEATURE_ID` and `BODY_MATCH` agree with the source atom
- every saved body face belongs to the validated source body
- all six directed source face rings uniquely match the independently generated wall

No `AllowMissingMatch` waiver is used. Do not derive a design-body link from volume, bounding box, saved body ordering or a fitted mass cache.

Proposed paths are `Core/TypedResolved/SavedBody/ReadSavedThinBody.py` (new), `Core/TypedResolved/Geometry/ColdThin.py` (new), and the class dispatch above. Keep the ordinary `ReadSavedBlindBody.py` whitelist intact unless root explicitly assigns a shared refactor.

Use the existing `ReadPrismFrame` with actual support/datum aliases and inverse-transform checks. From actual line endpoints A and B, form the unit local perpendicular `(-dy/L, dx/L)`. The measured wall intervals are:

| Native wall mode      | Interval along local perpendicular |
| --------------------- | ---------------------------------- |
| 0, one direction      | `[-D5, 0]`                         |
| 1, opposite direction | `[0, D5]`                          |
| 2, midplane           | `[-D5/2, D5/2]`                    |

Mode and sign are semantic source inputs, not a search against the saved body. Axial reversal uses the independent end-condition reverse flag and live D1. The existing polygon prism builder then generates the complete body and moments. The final research process compares volume, integrated volume, center of mass, bounds and every directed face ring to independently captured native output.

Mode 3, cap ends, bends, nonempty optional rows, nonlocal/shared thickness parameters, arbitrary open curves, multiple lines, draft, nonblind ends and offset starts remain outside this measured domain. Preserve `f30`, `f38`, `f40` and `f54` as source values. Do not normalize nonzero cap thickness when CapEnds is off, or invent meanings for unclassified fields.

## Required qualification

Before production qualification, run current-source whole-archive integration for all 40 controls, existing rectangle/revolve/line compatibility, published contradictory-owner/selector guards and complete model serialization. Then add independently generated same-family holdouts that were not used to derive these rules. An isolated second-control edit must establish active/inactive behavior for each claimed mode. Native editing, export, rebuild and target load acceptance remain separate requirements.

Keep `kit.research_read_status: unqualified` and report stage-specific evidence until every applicable CAD success criterion passes. This packet authorizes no native job and contains no writer implementation.
