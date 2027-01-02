# Cached component meshes need a unique definition

An assembly can load from bytes while its component files are unavailable. The [display resolver](../../../../../src/convert/adapters/solidworks/Assembly/MeshOwners.py) now requires one definition at every step before it can count cached triangles toward component coverage. It considers the local name and the numbered instance alias under the current parent. If the full expanded path also exists, every match must identify the same target.

Repeated occurrences of one part can use the same mesh. Distinct part definitions with a shared case-insensitive label cannot. An [old display caption](../../../../Gotchas/Conversion/Solidworks/Readers/Assemblies/DisplayOwnerCaptions.md) can still resolve through the local hierarchy. This rule leaves the stricter mate occurrence lookup intact.

The reader recognizes an exact expanded label even when the instance name contains a slash. Each such label starts a [separate display record](../../../../Gotchas/Conversion/Solidworks/Readers/Assemblies/DisplayRecordBoundaries.md). The reader checks the local aliases on the original tree edges before it assigns the mesh. For a historical caption, only a slash after the caption starts the next instance. Slashes inside a local name remain intact.

## Reading an assembly

Call `convert.open_document(payload, source_format="solidworks.sldasm", include_brep=False)` for a byte source. A strict read still needs a linked component or an unambiguous cached mesh for each required part, even with `include_tessellation=False`. A partial read with `strict=False` can expose the remaining definitions and valid meshes. Explicit deferred component loading retains its separate marker. Inspect the [source flags](../../../../Gotchas/Conversion/SolidworksAssemblyResolution.md) before relying on a linked part.

## Evidence

Windows SDK 32118aaf113504ac0014795fd02c510ac546df4a read the pinned #404 component assembly from bytes with no external parts. Both mesh owner IDs and 2,088 triangles survived JSON and produced identical OBJ digests to 3c05335716e0b3706b49766f27e41eea138ee299 on Python 3.13.0 and 3.14.6. Candidate execution is pending. No new SOLIDWORKS session, independent holdout or native qualification.

The [input](../../../../../tests/Convert/Solidworks/Assembly/NestedInputs.py) is `ENSAMBLAJE DE SEGURO DE ARBOL DE LEVAS.SLDASM` with SHA-256 `1b3e01c99ecf948103ddbe1636581f8ad273224352496236263835ef1f929e81`. The two returned OBJ files use per-mesh stored vertices and one-based faces. The output retains the original native-record diagnostic. No component is marked loaded.

| Definition | Vertices | Triangles | OBJ SHA-256 |
| --- | ---: | ---: | --- |
| `sldasm:definition:5` | 1210 | 1012 | `214c0a7923e798f67c172635f94da2381a0cab94a8cac9a6d4c8bed7b25bf369` |
| `sldasm:definition:8` | 1498 | 1076 | `f936c583bd8b3de46b493ca7b538487e89c21aca64836714775f0db10313e5c9` |

[Six integration cases](../../../../../tests/Convert/Solidworks/Assembly/MeshOwners/MeshOwnerTests.py) contrast matching and historical captions. Two references to the same definition remain valid. Conflicting definitions appear in both orders. The cases exercise strict, partial, filtered and deferred imports, mate identities and neutral JSON. The fixture changes a digit in one stored label without changing face data. These contrasts use the disclosed regression source.

Sixteen cases replace the second display label with current and historical paths for `A/B` and `A@B`. They cover a unique owner, repeated links, conflicting definitions and a sibling matching the numbered alias. Each case checks that the first mesh retains its faces in both normal and deferred reads. Two standalone display cases retain both record boundaries without a component tree. An [embedded at sign](../../../../Gotchas/Conversion/Solidworks/Readers/Assemblies/EmbeddedDisplayAtSign.md) requires an unambiguous exact label for ownership.

Windows export 2c4826077a336ac7c47721d5ee5395ba71e130e9 reproduced both mesh definitions, occurrence paths, diagnostics, 2,088 triangles and all OBJ hashes on both runtimes after the separator change. The historical caption contrasts await the shared queue.

Eight [mixed path cases](../../../../../tests/Convert/Solidworks/Assembly/MeshOwners/MixedLabelTests.py) exercise a [local name that spans two apparent components](../../../../Gotchas/Conversion/Solidworks/Readers/Assemblies/MixedDisplayNames.md). Current paths, unrelated names and matching definitions keep the second mesh. Conflicting definitions under an old caption leave it unassigned. A separate case changes both the instance name and caption and checks the first group of faces.

Windows SDK e3a5ef8b1b9732c301f1c3add21421a0c0f78756 on Python 3.13.0 and 3.14.6 preserved the two mesh definitions, occurrence paths, diagnostics and all 2,088 triangles from the disclosed #404 assembly after the boundary repair. All four OBJ exports matched 2c4826077a336ac7c47721d5ee5395ba71e130e9 byte for byte. The stale name and overlapping path cases use controlled archive edits and await the shared queue. No new SOLIDWORKS session, independent holdout or family qualification.
