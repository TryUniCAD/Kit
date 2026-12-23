# SOLIDWORKS thin extrusion semantics

The bounded scope contains 40 admitted native archives from four discovery cases of `extrude-thin`. No production code changed. Every full public SDK read repeats deterministically on accepted source `de83a5cbcc75cc50dd616277f75a8352d0ae7c5b`.

The reader already decodes the complete planar partition geometry. All 40 solids have six faces, twelve edges and eight vertices, and validate without topology errors. Integration of the decoded directed face rings reproduces native volume, centre of mass and bounds in all 40 files. This is 120 agreements. Their Brep body has an empty design-body link; the public body therefore correctly has no qualified volume or centroid. This is an ownership qualification gap, separate from geometry decoding.

The actual feature-owned `D1` and `D5` scalar locations reproduce native forward depth and wall thickness in all 40 files: 80 agreements. The native operation is `ExtruThin`, while the current neutral projection is an ordinary `ExtrusionFeature` with no thin-wall fields, unresolved direction and an unqualified `join` effect. The native capture requested a separate first body (`merge=false`). A saved request does not alone qualify the actual body producer.

[Baseline evidence](Evidence/Baseline.json) contains the original 200 agreements. [Profile evidence](Evidence/ProfileOwners.json) adds 40 agreements between actual typed line geometry and the independently reopened API's profile length. Neither report establishes a fully decoded feature. Source inventory, native-only records, body producer, full operation intent, same-family holdouts, writing and vendor acceptance remain open.

## Reproduction

Use the accepted source-only snapshot sealed by [ReaderPins.json](../SolidWorksBossGeometry/ReaderPins.json), the original private capture bundles, and unused output paths:

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksThinSemantics/InspectThin.py \
  --reader-root /path/to/accepted/source-only-snapshot \
  --evidence-root /path/to/retained/native-evidence \
  --output /path/to/new/external/output \
  --workers 4

.venv/bin/python re/CadCampaign20261204/SolidWorksThinSemantics/InspectProfileOwners.py \
  --reader-root /path/to/accepted/source-only-snapshot \
  --evidence-root /path/to/retained/native-evidence \
  --output /path/to/new/external/profile-report.json
```

Both commands verify the frozen reader before and after the reads, and verify native bundle and archive hashes. The first also verifies the original healthy before/after control pairs and repeats full public reads. The second follows the same complete configuration map and existing typed sketch member readers without changing or bypassing production grammar. The second records the unresolved relation-handle interpretation explicitly; it does not qualify the candidate as a rule.

The four cases vary depth, line length and thickness. Each has two unchanged baselines, edits to each driving value, inch display, principal YZ and XZ supports, negative extrusion direction and a midplane wall variant. All are discovery inputs; none is retroactively a holdout. Private CAD archives contain path metadata and remain outside the repository. No bytes are patched.

## Actual owner findings

The complete configuration graph, resolved header, system planes and origin parse before the profile. Typed point, line, length-dimension and relation records also parse. The existing final binding fails: `Sketch/Geometry.py::BindRelations` indexes lines by native ID, then uses the first field of the relation handle as that ID. In all 40 thin files the sole line has member index 1 and native ID 1, but its horizontal relation targets handle `(0, -1, 0)`. Its point slots are 0 and 1, and its typed length matches the API. Zero-based line roster position is a candidate interpretation. Exact loader qualification and legacy rectangle compatibility are still required before changing production binding.

[An existing rectangle contrast](Evidence/RectangleContrast.json), archive SHA-256 `94a8e6a537c25b18abbff9c971982ee4ab65ff2e99f981d766b866ac73300037`, explains why the earlier binding worked: its flagged leading line has native ID -1 at roster slot 0, followed by native IDs 1–4 at slots 1–4. The separate saved member-index order is 0, 1, 4, 3, 2. All four relation handles match roster slots, not the separate member-index ordering. The thin profile lacks that leading member. Existing [P05 selection evidence](../../solidworks/records/P05TypedRevolveAxisBoundary.md) also distinguishes a line handle's wire row from its permanent mark and native creation ID. This is supporting recorded authority, not a substitute for compatibility verification.

`moThinSpec_c` schema 1 occurs once in each file. Its first payload field is a class-reference pointer, not a directly stored thin-mode integer. The live D5 scalar is 707 bytes after the payload start in these 40 files. This positional agreement is not a typed class grammar. A bounded diagnostic scan found no common i32 position in the first 1,800 payload bytes equal to the API's thin type across all inputs. Neither observation authorizes a fixed-offset production rule.

The [official thin-wall enumeration](https://help.solidworks.com/2026/english/api/swconst/SOLIDWORKS.Interop.swconst~SOLIDWORKS.Interop.swconst.swThinWallType_e.html) names 0 one-direction, 1 opposite-direction, 2 midplane and 3 two-direction. Native readings contain type 1 in 32 files, type 0 in the four XZ-support saves, and type 2 in the four midplane-wall saves. The author's support-frame flip determines the native side code. Extrusion reversal is separate: the negative-direction variant retains type 1. `thickness2_m` is zero throughout; two-direction wall behavior is not qualified. The [API member inventory](https://help.solidworks.com/2025/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IExtrudeFeatureData2_members.html?id=2.2.1.142.0) independently exposes wall thickness, thin type, extrusion direction and merge as separate controls.

## Loader tooling

The older serializer map identifies the thin classes, but does not document their complete field grammar. Its binary SHA differs from the installed native module. Old addresses must not be used on the current binary.

The parent-authorized pinned REA 6.7.0 capability probe ran over the existing offline SSH actor. `capabilities` exited 0. `doctor` emitted valid JSON but reached its 45-second bound; process success is not claimed. Node and host checks were healthy; Ghidra, Hopper, IDA, JADX and Kuna analysis engines were unavailable. The documented JDK location was absent. [Sanitized tool evidence](Evidence/ToolAvailability.json) preserves exact hashes and limitations; raw configuration diagnostics remain private. No provider setup, installation, model, heavy analysis or CAD session ran.

[RepairContract.md](RepairContract.md) separates the first binding issue from the remaining complete thin-operation contract. Root owns production file claims, planning/project synchronization and delivery. The scope remains In Progress.
