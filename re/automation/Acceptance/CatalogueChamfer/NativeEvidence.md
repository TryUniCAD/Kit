# Measured chamfer desktop qualification

The native owner ran a new four-case qualification cohort on exact composed source
`0309cd59bfc7a7a24cfe0137b944b196c1b764c5` at
`D:/KitRuns/ChamferQualification20261205`. The builder source is
`8c59e537f7b1c69561a97692c2b75f1c13373f4a`; acceptance is bound to the composition,
not the whole standalone builder runtime. The explicit licensed host configuration
hash is `da103cc556c82b5449908dc29dd68f4472109d7d030a059eba2178c86bc9e556`.
No vendor binary or native CAD file is distributed in this PR.

[NativeAudit.json](NativeAudit.json) retains all 16 archive SHA hashes/sizes,
40 typed measurement witnesses, eight owned lifetimes, phase controls, four
configuration/measurement receipt bindings, five published artifacts, all 255
source pins verified against the frozen composition, four fresh checkpoint
identities and 52 checkpoint file bindings. Its SHA is
`bdb3a62223a2770048f8baa648eee515ecd4a09b3d51e2aecd350a39ad27102e`.
The independent read-only audit found no inconsistency in this bounded evidence.
The initial inspection schema assumptions and their correction are disclosed in
that audit; originals and vendor receipts were never rewritten.

## Controlled measurements

| Baseline distance mm | Edit mm | Expected baseline volume mm3 | Expected edited volume mm3 | Author PID | Fresh reopen PID |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 0.525 | 7998.750000000 | 7998.621875000 | 15480 | 25720 |
| 2 | 3 | 7980.000000000 | 7955.000000000 | 14784 | 1208 |
| 2.75 | 2.8875 | 7962.187500000 | 7958.311718750 | 4616 | 25692 |
| 5 | 4.75 | 7875.000000000 | 7887.187500000 | 16720 | 27896 |

Each case has four saved archives: baseline a, baseline b, edited distance and
units-inch. Each baseline was reopened by its own second fresh owner; all 16
saved-file readbacks occur within those four second-phase owners, rather than
16 separate fresh applications. Ten measurement witnesses per case cover build,
fresh reopen, unchanged rebuild, edit, restore, inch units and all four saved files.

All 40 witnesses show one named SeedBody, the fully defined XY driving rectangle,
40/20/10 mm named driving dimensions, a blind positive-Z non-thin seed and healthy,
unsuppressed SeedProfile/SeedFeature/RecipeFeature owners. Native Chamfer type 1,
distance getter side 0, fixed pi/4 angle, zero second distance, false equal/flip/
keep/tangent flags and the unique semantic edge at (40,20,z) agree with the input.
The typed driving binding follows each edit and its restoration. The inch variant
uses native unit code 3 and preserves physical geometry.

Independent triangular-prism removal gives `V = 8000 - 5*d*d` and removed centroid
`(40-d/3,20-d/3,5)`. Maximum observed volume error was
`3.637978807091713e-12` mm3 and centroid component error
`7.105427357601002e-15` mm; seed bounds were preserved. Healthy controls bracket
both phases and retain their hash, body count, volume and centroid.

## Owned desktop shutdown

All eight owners have observed exits through **planned owned force stop**, exit
code 1, with `forced_stop=true`, `normal_exit_requested=false` and no cleanup
errors or lifetime failure. There are **zero graceful exits**. Author owners retain
two documents (control plus baseline); second owners retain five (control plus
four saved archives). Every retained document hash and owner PID/creation/nonce/
manifest/phase binding was checked, including the independent phase order.

The exact source dispatch in VerifySolid.py selects the desktop guard for this
explicit exit method. VerifyDesktopCatalogue.py requires both owned lifetime
witnesses, matching identities, healthy bracketing controls, retained-file hashes
and complete archive rosters. Guard hashes are retained in NativeAudit.json:

- VerifySolid.py: `39e77443abda3e6c957a353300936de961dc0ae0f5a6d6ad0aaee90a7d2162fe`
- VerifyDesktopCatalogue.py: `90be49976012867858d15207bacd91088a954d0572fb0e4ed5b15abe51b61bb6`

This is the bounded research desktop contract. Ordinary graceful-exit verification
and production CAD/application acceptance remain separate unfinished work.

## Source and unresolved outcomes

Twelve of the 14 builder/proof runtime paths are whole-file byte-identical to the
composition. ConfiguredCapture.cs adds existing desktop retention, stage PID and
primary-failure handling; BuildProgram.cs differs only in the existing
CloseAfterFailure catch. Exact differences and both hashes are retained, so this
record does not relabel standalone source8c59 as a fully accepted runtime.

Canonical output reports four native-verified cases, all four decode_unresolved,
portable_complete false and no supervisor failures. All 16 archive reader results
are deterministic and unresolved; every raw sample and finding is retained.
All 16 nonmatching native-name comparisons are the generated Exploded Views 19
label at `/feature_timeline/$tuple/23/name`. Unresolved totals are native-only
416, retained bytes 432, missing name 16, reader diagnostics 16, incomplete source
inventory 16, unavailable native acceptance 16, direction/frame/operation evidence
16 and uninterpreted native code 16. The latter is the seed extrusion
`/feature_timeline/$tuple/26/attributes/end_condition`; no rule or value is inferred.
No unresolved evidence was dropped to admit this builder.

The public programme exited 2 with coverage_incomplete and blocked reason
`authoring jobs are settled with unresolved coverage`. Its reported interval was
238.924 seconds; the enclosing command receipt separately reports 244.3779455
seconds. These are different intervals, with no causal performance claim.

Original 62-case and fillet-four result/plan hashes remain unchanged and the new
four IDs have zero overlap with those 66. The written recipe has no listed extra
variations, so its native report marks all_written_variations_verified true for
the fixed 45-degree contract; that does not admit discovery or wider chamfers.
Qualification-only routing remains. Broader angles/modes, portable semantics,
ordinary graceful-exit qualification and full product CAD acceptance remain open.
