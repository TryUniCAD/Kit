# Source-only plane grammar handoff

The five source files are frozen and the candidate process checks passed. [StageManifest.json](StageManifest.json) is the authoritative owned-path roster. [Candidate5/ProcessReport.json](Candidate5/ProcessReport.json) is the successful explicit-whitelist PC result. Root independent verification, commit and accepted-source replay remain pending. No commit, push or PR was made by this child.

## Reproduction on the private PC

Keep original CAD and complete SDK JSON on the PC. Only independently authored SDK source and research tools may be staged from this checkout.

The source-only archive is `/private/tmp/KitOffsetGrammarSource5_20261204.tar.gz`, SHA-256 `91eba60e2bb9a42751b5aabf810b6a305f4e64d21f29c8bda3e6c6e18ed8bf53`. It contains exact accepted HEAD source plus the five approved overlays, their 4,812-file pins, and the accepted baseline registry companion. Its accepted source base is `28eefad08d7b0c36e7791fa49651c379169820c0`. The frozen local source is `/private/tmp/KitOffsetGrammarSource5_20261204`.

Have the sole PC transport owner extract it to an unused source directory. Stage [VerifyCandidateFixed.py](VerifyCandidateFixed.py), then use the pinned Python interpreter:

```text
python VerifyCandidateFixed.py --root EXTRACTED_SOURCE --capture ORIGINAL_PLANE_OFFSET_DISCOVERY_0 --output UNUSED_PRIVATE_OUTPUT
```

The verifier creates a private accepted-baseline source tree beside the unused output, checks all source and original hashes, and runs four independent worker processes at a time. It compares all three original inputs in both SDK geometry modes, repeats and reconstructs their JSON, compares complete production graphs with frozen research digests and native controls, and exercises wrong-parent-class, parsed-version and cold-context refusals.

The actual wrong-parent contradiction changes one decoded node class inside the parser process. It leaves original file bytes untouched, restores the callback and descriptor, and requires the precise `BodyUnsupported` guard, schema/field path and unchanged 4,812 source/input pins. It is not a saved malformed CAD or native-oracle test.

The detailed metadata report stays private. Standard output contains only the explicit case-label/identifier, hash, numeric counter/comparison and preservation-boolean whitelist. Never substitute a generic full child-report transfer. The semantic opaque counter is explicitly unavailable.

## Preserved history

- `ReaderPins.json` and the 4,810-file snapshot/archive retain the superseded combined-table candidate that failed `SPL001`
- `Candidate5/DescriptorEquality.json` proves the split descriptor byte identity
- `VerifyCandidate.py` and `FailedCandidate5/` retain the first incorrect expected-message assertion and successful narrow diagnosis
- `VerifyCandidateFixed.py` and `Candidate5/ProcessReport.json` retain the corrected guard-specific acceptance
- `LocalChecks.json` records actual local checks, including 54 existing optional-corpus skips, which do not cover the private plane corpus

Raw flags `fa0`, `fa4` and `fb4`, negative/alternate constructions, heldouts, the dedicated neutral model, live support-plane binding and native converted-output acceptance remain separate work. The research source graph retains three existing fixed native fields; grammar closure does not make those semantics portable.
