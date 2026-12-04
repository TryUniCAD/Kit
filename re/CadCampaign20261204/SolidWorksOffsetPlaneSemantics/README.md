# SOLIDWORKS offset-plane live binding investigation

Status: In Progress. This is a source-ownership investigation, not a feature-completion claim. The scope is `sw:family:planes:offset-plane`; `/root/sw_busy_repair` remains the sole PC transport and native owner. This child runs no CAD jobs.

## Current verified source stage

The approved production candidate is frozen at [Production/Candidate5/ReaderPins.json](Production/Candidate5/ReaderPins.json): accepted HEAD `28eefad08d7b0c36e7791fa49651c379169820c0` plus five owned source overlays, 4,812 authored files. Unrelated uncommitted Scale work is excluded in the snapshot without altering that checkout. [The exact manifest](Production/StageManifest.json) lists source and documentation ownership.

[The explicit-whitelist PC receipt](Production/Candidate5/ProcessReport.json) passes 18 fresh subprocesses over the original A/E/B files. The source graphs close and repeat with zero missing/provisional schemas. Six public SDK read-mode comparisons are byte-identical to the 4,808-file accepted source baseline. Live controls agree with independent native 15→18→15 mm observations; nine wrong-parent/version/cold checks refuse. Native writer, command and FreeCAD accounting gates remain refused after metadata removal. The local frozen-source suite passes 391 cases with 54 pre-existing optional-corpus skips, and all five source files pass formatting, steering and type checks.

The first combined table failed declaration-size policy; a five-file split preserves all 10,914 descriptor bytes. The first PC verifier expected an unprefixed diagnostic; its failed run and exact-whitelist diagnosis remain historical evidence. The corrected verifier proves the owning guard path and exception type rather than accepting an arbitrary error. Automatic review rejected forwarding full child JSON, so the successful replay returns an explicit summary whitelist; detailed metadata remains on the PC.

The body report contains three existing fixed 16-byte fields and four typed binary64 arrays per file. Its semantic opaque counter is unavailable. These facts do not qualify complete portable semantics. Root independent verification/commit and accepted-revision replay remain pending; feature status stays In Progress.

## Observed failure

The accepted d38 SDK returns one owned driving `offset_mm` parameter and a static `ReferencePlaneFeature.offset` that agree with the independently captured A/E/B values: 15, 18 and 15 mm. Its current plane origin and all three axes also match native measurements. All three `SupportPlane.offset_parameter_id` fields are null.

`Core/Adapter.py::Planes` constructs the prospective identity with literal `D1`. Renaming the native control breaks that link. `BuildFeature` separately copies the first legacy dimension classified as `offset` into a static value. Neither operation proves that the neutral plane remains driven by the actual source control.

The observed source parameter and frame remain useful evidence, but replacing the literal with `offset_mm`, picking a sole numeric value, or inferring the owner from a matching frame would not repair the missing source proof.

## Source-grammar prerequisite — initial finding

The metadata-only full source-graph probe uses accepted revision `d38d36090b265ea81e23c3f978336241485cecbd`. `ReadNativeLink(..., ReadSource=True)` refuses all three original archives with `BodyUnsupported` and encountered class `moFaceRefPlnData_c`. The three source hashes agree with the original pilot.

This identifies a missing class in the attempted graph. It does **not** identify the selected feature as face-supported. The enclosing owner, aliases and complete cursor must be established before interpreting the class in this case.

The next bounded work is matching-build serializer/RTTI inspection and a partial-allocation diagnostic. Partial nodes locate the failure and surviving control references; they never count as a complete source graph. The matching installed `sldmodu.dll` remains on the PC, SHA-256 `2201734ebe0106efde5a93e306067b4b5e2fdb0ba70bf38ce9a59242b283cb99`. Historical addresses from other hashes are not reused.

## Privacy and custody

Original CAD files, streams, full SDK JSON and retained native payloads stay on the PC. The earlier raw egress was automatically rejected; no retry or alternate raw-transfer route is part of this investigation. Outputs contain only whitelisted scalar/reference/span/class facts, hashes and comparison results. Static listings and licensed binaries stay outside checkouts on the PC.

[The register](Register.json) records the current prerequisite. [The pilot](Evidence/Pilot.json) and [the strict owner-chain refusal](Evidence/OwnerChainRefusal.json) are observations, not qualified semantic acceptance. The approved five-file source-grammar stage now closes this prerequisite for the three original positive-offset inputs. The dedicated neutral model and live public binding remain a separate proposal.
