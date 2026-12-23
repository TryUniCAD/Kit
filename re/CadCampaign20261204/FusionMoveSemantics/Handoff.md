# Move projection handoff

Bounded implementation and offline verification are ready for root review. No commit, push, PR, project change or native application job was performed by this worker.

Tested root HEAD: `a7cf9be554b10c9ceb6d42e7b9f44c0308c6671d`, with the exact 18 uncommitted production/test source hashes in [ProcessChecks.json](Evidence/ProcessChecks.json). Before/after source hashes and HEAD were unchanged during the final run. All 3712 loaded production source pins recorded by the independent semantic comparison were subsequently read back unchanged.

## Actual result

- Two real native archives project `BoundMove`, preserving three live controls and the selected historical source body
- `d6` → `dx_mm` current translation changes from 10 mm to 15 mm; `d7` and `d8` preserve constant `0 mm` expressions
- Target chain 305 → 308 → 302 → 296 resolves exact same-asset/component/scope creator 264 and original final body identity
- Cached translation matrix agrees with live XYZ; current Move start/end states 9→10 and 24→25 agree with the exact closed width-four ASM history
- Before/source and after/moved geometry pass unchanged prism point, line, plane, name and incidence checks; source names remain six identical counted terms; six added nested terms retain their raw typed tokens without identifying component 303 as native feature object 304
- Bounds change from (10,0,0)–(50,20,10) to (15,0,0)–(55,20,10) mm; both remain 8000 mm³, 2800 mm² and 6/12/8 topology
- 96 exact comparisons against independent native reopened, rebuilt and edited observations; complete document JSON roundtrip
- 47 real archive/component compatibility checks pass, including 21 Move cases and 26 existing Scale/native/schema checks; malformed methods, frames, owners, historical creator, control values, state ids, nested attribute links, mixed components and ASM points refuse projection
- Four real CLI subprocesses: partial decode returns actual `BoundMove`; strict decode exits 1 with unchanged `Native Fusion projection requires a sketch followed by one extrusion`

## Delivery files and checks

[OwnedFiles.json](OwnedFiles.json) is the complete explicit path/hash inventory; root owns staging and commits. [SourcePins.json](Evidence/SourcePins.json) records the broader loaded source closure. [CLI checks](Evidence/CliChecks.json) retain actual subprocess arguments and outcomes. Complete decoded data is attached in the two `Evidence/MoveBody*.Document.json` files with original archive bytes and vendor extras retained.

Black, Mypy and Pyright pass all 18 owned production/test paths; bounded steering passes 13 new paths and four shared paths, and Markdown checks pass. The original `FeatureKind` class splitting baseline records 45 logical lines; the required canonical `MOVE` and compatibility `KMove` members make 47. Its single SPL001 remains explicit, unsuppressed debt under root's approved narrow scope. This is a delivery gate limitation, not a fully green steering claim. No enum base behavior or broad type policy was changed.

Production paths are limited to nine new `Formats/Fusion/Moves/*.py` modules, `FeatureBoundMove.py`, `MoveValues.py`, and five narrow integration files: `DocumentRead.py`, `DocumentDefValidate.py`, `interchange/__init__.py`, `EnumFeatures.py` and FreeCAD `Protocol.py`. Existing Scale files, `CheckClasses`, `ReadNames`, `ReadDocSchemas`, generic ASM readers, writers and generator capability registration are unchanged by this worker.

## Open acceptance

Completed campaign features: zero. Root must synchronize bounded evidence/status without marking the parent feature Done. No same-family held-out qualification, other move mode, native writer or vendor conversion acceptance is supplied. Strict projection and generator refusal remain; FreeCAD explicitly classifies the new move kind as unsupported for writing. The prior source archive is retained for research provenance and never becomes writer donor data.
