# Freeze the typed source path for blind sketch-hole depth

Train a fresh depth model with the existing [guarded cycle](HoleDepthGuardedCycle.md). The model now includes `typed_source_paths.depth_m`. Existing models without that descriptor require a new freeze and independent validation. Keep previously exposed cases excluded. Do not edit historical models or reuse validation evidence as unseen.

The path begins at the owned blind end. It follows the display distance dimension, its single local handle, the parallel plane distance dimension and the length parameter. The reader checks class, schema, nesting, references, branch and scalar span. The projected value remains in metres. Only the exact declared path is supported. A descriptor cannot supply an offset or a new operation.

Validation checks the descriptor before consuming validation receipts and uses it for scalar extraction. The working-file projection checks the same descriptor before accessing the target. Native acceptance, general rule generation and production publication remain outside this research change.

## Verification

Thirteen isolated synthetic Python processes exercised a depth of 0.00625 m and twelve refusals covering invalid paths, wrong schemas, foreign references, duplicate handles, changed ownership and alternative branches. Worker-entry refusals used substitute dependencies to detect unexpected downstream access. No native parts or validation cases were opened.

A new freeze includes the path reader in its gate inventory. Qualification explicitly requires that module and rechecks frozen inputs before reading control receipts. Missing or changed module pins were rejected in a synthetic gate exercise.

A separate process exercised the real SDK archive node, runtime class, native row and scalar readers using an artificial graph, disabled file entry points and a local assertion helper. It accepted one valid scalar and rejected 15 mismatches. This establishes behavior on constructed nodes only.

The [compiled walker](CompiledDepthWalker.md) now reuses the reviewed selectors across observations and checks the end of the scalar span before indexing the stream.
