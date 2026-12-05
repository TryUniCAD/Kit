# Cut semantics handoff

The three production paths are stable and ready for root review. No commit, PR, push, native job or planning mutation was made. The prior 11 Fusion selection artifacts remain byte-identical to their handoff index.

## Production and compatibility paths

- `src/convert/adapters/solidworks/Core/Cut/CutBaseBoss.py` — new complete-proof first-creator guard; SHA-256 `bd7e19f4a086ffa780d43f845235963bf7a8b1cccb3a583b9240b14fed867c89`
- `src/convert/adapters/solidworks/Core/Cut/CutOpProjection.py` — atomic earlier creator plus existing final cut projection; SHA-256 `ed1c18ed9e2b7c974b4721efb9958dabb142fee36a22f5ad3b8aec8be69eaf71`
- `src/convert/adapters/solidworks/Core/Cut/FaceProjection.py` — consume a proven active creator while retaining exact cut face ownership; SHA-256 `72c8f6cc6e2e1ac93f27b3a2e734ab18d6aa13a30556b13a24191361a5252b40`
- Three new public archive integration modules under `tests/Convert/Integration/Solidworks/CutHistory/`
- Narrow old-JOIN expectation corrections in `FirstBossOperationTests.py::TestScopedCut` and `CircleOnly/CircleRefuseTests.py::CheckSolidRead`; all prior source, cut, body and refusal checks retained

Every path and test hash is recorded in [the artifact index](ArtifactIndex.json). Source architecture, rationale, names and declarations pass steering. Pyright reports zero diagnostics. Strict targeted Mypy passes all eight changed source/test files with imported-dependency diagnostics excluded through `--follow-imports=silent`. Black passes eight source/test and two research files. Maintained Markdown passes pinned Prettier 3.8.1.

## Evidence

[The final report](Evidence/RepairedReport.json) covers all 66 native archives from six P04 cases, including 36 driving edits, repeated baselines, six YZ variants, six inch-unit variants and six through-all variants. It records 2,616 agreements, zero mismatches, 126 exact owner-linked D1 scalars, complete history/target ownership, full SDK mass and geometry, independent stock/tool intent differences, and all directed result rings. The same final tool against the accepted baseline yields exactly 66 first-creator label mismatches and no other mismatch.

The full 66-file pinned process repeats the same final report digest. Three integrity processes refuse before publication. Fifty-two public archive compatibility checks pass; the new archive mutations independently refuse wrong source order, target owner and profile dependency. No private native file or patched fixture was copied into the repository.

| Artifact                              | SHA-256                                                            |
| ------------------------------------- | ------------------------------------------------------------------ |
| Baseline report                       | `02f64a2847844cd837b2ed096d888f31ad84d8b9a096b4a20d0c6eecbcee5e23` |
| Repaired report                       | `dd8b322263d86aa989c7c980022437ffd0a51a6f903966abb7aaf4b3dcd90b74` |
| Source/data pins                      | `c2d773c5ef71e6e33300231e693ecb3d0f8826a42d5c4dfe253c64c7e3815741` |
| CLI process checks                    | `47a50d0b45cb19455ebb1a5c67f9e8172b9f20ba057dffec5cc6c5ec0f7677d7` |
| Local compatibility and static checks | `2e943fc503b02a4cb7b7d26ed582bc5368b4e025d579971bd4e9199dccaf9bae` |

Use the exact two reproduction commands in [README.md](README.md), with new external outputs. The frozen accepted baseline is `/private/tmp/KitSwCutReaderA7cf20261204`; the final repaired snapshot is `/private/tmp/KitSwCutFinalReader20261204`. Both are authored-source archives, without CAD files or vendor software. Current unrelated Fusion and sketch edits do not affect these exact source pins.

## Limits retained

The API reverse flag is zero for both boss and cut. The neutral cut's `reversed=True` supplies the physically inward direction against the actual face-sketch normal; frame and resulting geometry agree, so the flags are not treated as identical semantics.

The existing native reports contain no direct body bounds. API sketch/depth-derived stock bounds are separately labelled. Each archive still contains 26 native-only feature definitions. No acceptance flag is promoted; same-family held-out qualification, complete native source domains, writer support and native converted-output acceptance remain open. The count of fully decoded campaign features remains zero.

Root retains central scope and evidence synchronization. This bounded source repair does not close any parent feature or acceptance stage.
