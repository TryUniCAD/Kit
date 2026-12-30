# Replay the licensed paired sources

On 2026-12-30 the [paired preflight](../PairedEvidenceManifest.md) verified all 30 licensed SOLIDWORKS saves at [`207bb542e8`](https://github.com/TryUniCAD/Kit/commit/207bb542e8fe79c9f66c5ed56ad8907f68bf7a31).
The [request](../../../../../re/PairedAdmission20261230/Request.json) and [result](../../../../../re/PairedAdmission20261230/Preflight.json) contain public evidence references only.
Keep all operator files outside Git.

## Recover the original observations

The [principal](../../Workers/SolidWorks/PrincipalReadback.md) and [circle](../../Workers/SolidWorks/CircleBindingReadback.md) reports matched the operator's earlier normalized bytes.
They cover six rectangles, eight blind bosses and five circles. Only the original receipt chain was replayed for P02.
The [original-order P04 controller run](../../Workers/SolidWorks/FinalControlVisibility.md#original-order-queued-confirmation) at `9fc3c9a238f3128691e6b6a90e7769fffdb82a65` supplies eleven licensed cut observations.
The controller receipt pins the result, which pins the four accepted files by length and digest. The before and after inventories matched the published digest.

| P04 artifact | SHA-256 |
| --- | --- |
| Controller receipt | `457761181885a556a6cc4b2d7d687a3a5aade2dd556087ac3e59579cc56421f1` |
| Controller result | `f7f654e4e8ca7c13b8c448f79b889905632290f00a5636c2e90acfab8e07f7d7` |
| Dispatch | `1a7d6cbecedc0d73d7c3e121b166488868896ec5eb3bde0ebe09d430e368fc3d` |
| Receipt | `42ce3bf770e9429a2d43a95fa5bc04edbc958fcfbb68bcd45ceda8258420a896` |
| Plan | `b3b3a64c756352b384ce4b7cd8091b327cbe8562685d2f4df48bba959c016a2c` |
| Measurements | `4155be6166168634e5cc99b3ff9381f6cedce91ce54bc2a8407ba299972dfb12` |
| Final body report | `43d69b1c6125dcd243797ff2fca101b13691f3e7d25ec4192dbc18b4c0ce6743` |
| Support report | `b60cbb1af1e59fecb3fb74b1decf53c5a8d674a5db410cf6cdaf76708f8f9814` |
| Sketch report | `0985bcf8139306f57f61eacbc6c938a6d52b27c697cb5cbeff7ed5b114c09b0c` |
| Cut history report | `c9a9ca61ff8db924829ee332e6b03afaeaca6de836fd1dd4620f56f96dc1a087` |

The [earlier run](../../Readers/Comparison/HistoricalCutBodyEvidence.md) at `face264e` has its own receipt and measurements.
Its private inputs were unavailable. Separate requests substituting that receipt digest or that report digest into the later run both exited 1 without a report.

## Reproduce the check

Use Python 3.14 and the exact target checkout with the full capture and collector Git objects.
Copy the public request outside that checkout. Under the private evidence root, stage the principal dispatch and three `readback.*.json` files in `Principal`.
Use the original `plan.json`, `receipt.json` and `measurements.json` in `Circle` and `Cut`.
For the controller's accepted P04 outputs remove only the `readback.` filename prefix when copying. Verify the bytes against the table.

```sh
python re/automation/PairedEvidenceManifest.py \
  --manifest /private/path/Request.json \
  --manifest-sha256 a4e6070457bdecc2f509621bf6e681914b22407c750f0ae4444974bf2bef81eb \
  --evidence-root /private/path/Evidence
```

With the published Git history and these sealed inputs, exit 2 returned SHA-256 `db310dc706c300a4e2a7808dc5cc013f013d96f642a0f8dfa020848fd1907225`.
Each SOLIDWORKS record reported `verified_same_format_observations`.
All four Fusion records reported `waiting_source_handoff` on this checkout.
Previously reported [Fusion evidence](RecoveredFusionEvidence.md) remains distinct from this replay.

## What the sources establish

Windows and macOS independently reproduced the same 27,765-byte P04 final body report.
All eleven variants retained the recorded topology counts and stayed within the declared bounds, center and volume tolerances across rebuild and against historical Fusion measurements.
Both eleven-file archive rosters matched the pinned capture at `89c25945f5833ad9c3a1c6c683df510b5702dd54` and the target.
The Fusion baseline B observation preceded its repeat export. The other ten observations came from same-process reopens.

The [discovery comparison](../PairedDiscoveryReplay.md) ran through the A03 supervisor on macOS with Python 3.14.6. It found zero unexpected differences across the 25 P01, P03 and P04 pairs.
Its first attempt in the verification store reached `waiting_ci`. Controller receipt `dbd7151c640630080bf9225fe7f93e62b2cb2009dd43fedf250839b6d2860ee3` pins result `9bfab89fccc25fc48cfb8b4ebc35a860843e62ee6bd019b7da1b7e662fa8c450`. Hosted acceptance remains separate.
The canonical save roster digest was `f4ff4fca58aa3c32bb57d890a1c74b8d69714887d8acea5e24f46b69b5c523f1`.
The comparison deliberately preserves these distinctions.

- All 14 rectangles and boss profiles agree on width operand order and reverse the height operands. All six P01 loop declarations differ. All 14 differ in inferred endpoint coincidences.
- The eight bosses match in signed extent, including the reversed direction.
- The eleven cuts match in final body and termination. SOLIDWORKS uses left and bottom offsets. Fusion uses a construction diagonal and midpoint dimensions. The blind versus through-all control differed by 480 mm³ despite identical bounds.

These observations leave sketch intent, independent source inventory and [frozen-rule evaluation](../SupplementalEvidenceBaseline.md) open.
No P05 design was evaluated. The [owning register](../../../../Reference/Research/AutomationSteps.md#a02d-pairedcutadmission) keeps qualification separate from native conversion acceptance.

## Check the cut at four history stages

On 2026-12-30 two separate background sessions of SOLIDWORKS 34.4.1 on Windows measured all eleven original parts.
The [input plan](../../../../../re/PairedAdmission20261230/StageInputs.json) pins the archives, two support modules and the control at `2a2874fa60`.
The controller limited the resource to one job. Each session opened read-only scratch copies, verified the source and scratch hashes after closing, and exited normally.
All opens had zero errors and warnings. All four control readings were 881,814.3482038013 mm³.

The first setup attempt could not read a plan in another Windows account's private directory.
The controller retained failed receipt `e763d042804ee0f4fd53c3e04ffdec9b1aa64cef65f92dfad2d3c349fa5f168d`.
The next submission carried the verified plan to the application job's own directory. No access permissions changed.
The [collector](../../../../../re/PairedAdmission20261230/SolidWorksStage.py) takes an attached, empty `app`, a private `work` path and absolute `trusted_checkout` and `original_measurements` paths from the operator.
Its checked-in version reads the adjacent plan and omits the private paths. The operating statements matched the submitted second collector after accounting for those inputs, formatting and two unused imports.

1. Open the finished part. Get the supporting face from the cut sketch, capture its persistent reference and measure the remaining cap.
2. Use [selection access](https://help.solidworks.com/2021/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IExtrudeFeatureData2~AccessSelections.html) on the cut. Check its selected bodies against the supporting face's body, measure the intact cap and release selection access.
3. Roll back to immediately after the boss. Resolve the saved face and measure it again. The cut sketch is downstream of this marker.
4. Restore the end of the tree and rebuild. Verify the sketch reference, face producer, area, volume, center and topology counts. The documents reported unsaved changes after rollback. Close only the owned background copies without saving.

Both sessions agreed at all 44 stages. The saved cut selected one support body in every part with feature scope enabled and automatic selection off.
The baseline had an intact area of 800 mm² and a finished area of 720 mm². The boss volume was 8,000 mm³.
The 4 mm blind cut left 7,680 mm³. The through-all cut left 7,200 mm³. Its inactive raw depth supplied no driving dimension.
The second session also resolved the six original boss face references from each `9fc3c9a2` part at each stage.
The two identity APIs agreed on 44 support matches and 220 distinct controls. [Reference bytes changed](../../../../Gotchas/Research/Workers/SolidWorks/Reference/FaceReferenceBytesAcrossReopens.md) even for every match.

| Private folder | Controller receipt SHA-256 | Outcome SHA-256 |
| --- | --- | --- |
| `SupportRoster01` | `5c09b6e84b807a2fca5e0457d5dea253ba40c7373f5030f59dc2aa60391c3c0f` | `6dfde2fefb347858e37935aea2f4316b6e79abc1464ef956dfafb73de740a830` |
| `IdentityRoster01` | `a154f3790432b3f417c36852c958130f3bf6d93c8093fa2f9af841960ab4879c` | `9494817e95c847e255fefd50014fd95fa8bfc385e74d3ba8580c9e01168901ff` |

Use the [replay command](../../../../../re/PairedAdmission20261230/StageReplay.py) at [`b521734cd3`](https://github.com/TryUniCAD/Kit/commit/b521734cd38ecdc569ab22c681aa09bb1b78213e) with the capture and collector Git objects.
Under a private root, keep the earlier `Evidence/Cut` files and the original `Outcome.json` and `Report.json` in each folder above.
The command reads the pinned outcomes and reports. The controller receipts remain separate operator records.

```sh
python re/PairedAdmission20261230/StageReplay.py --operator-root /private/path
```

The [normalized result](../../../../../re/PairedAdmission20261230/StageEvidence.json) had SHA-256 `01ac3857aeca3d399d6db80b43bed58a1bd533045a42f1ecf6e8b7524d24c4e6`.
The Windows operator reproduced that digest from the original three accepted files and four new session records after normalizing CRLF to LF.
The unchanged Windows output had SHA-256 `ea26c3607e3c8c259438f795d88a18c0d27b51bf3877c5c698cf1f06d9193e46`.
Swapping the reports, changing one match byte, substituting a circle receipt or linking a report each exited 1 without a result.
This confirms SOLIDWORKS source selection on this single-body roster. Multiple-body behavior and cross-format qualification remain open.

## Check dimension order across edits

The [operand comparison](../../../../../re/PairedAdmission20261230/OperandReplay.py) at [`fc4080cf4c`](https://github.com/TryUniCAD/Kit/commit/fc4080cf4c4e179d7b67e74d82f6af53a20f0cd2) uses the licensed SOLIDWORKS attachments before and after rebuild.
It maps the points into model coordinates using each measured sketch transform. On the Fusion side it follows the saved dimension operands to the endpoints identified by the historical observations.
It compares each ordered pair in both directions. A missing match or a match in both directions fails the check.
The six report digests and both measurement digests are fixed independently of the files supplied to this command.

| Driving dimensions per rebuild stage | Same order | Reverse order |
| --- | ---: | ---: |
| Width and height on six P01, eight P03 and eleven P04 base profiles | 25 widths | 25 heights |
| Width and height on eleven P04 cut profiles | 11 widths | 11 heights |

Both stages produced the same order for each of the 72 dimensions. The eight signed boss displacements agreed, including the negative direction.
All eleven cut centers agreed within 0.000001 mm. Each end of the Fusion construction diagonal matched one measured SOLIDWORKS cut corner.
Increasing the base width from 40 to 44 mm moved the center from 20 to 22 mm along its width axis.
Increasing the cut width from 10 to 12 mm left that center at 20 mm. The SOLIDWORKS left offset changed from 15 to 14 mm.
The two positioning graphs still differ. Preserve the operand order, equations and supporting face when comparing intent.
Historical Fusion observations cannot establish the result of a fresh application restart.

To reproduce the six input reports, use Python 3.14 and the clean [`2bb60bdd03` checkout](https://github.com/TryUniCAD/Kit/commit/2bb60bdd0361f240db581de8a7cc000448ffb18d) with full Git history.
Use the private `Evidence` directory described above and an unused `Reports` directory beside it. Preserve LF endings for the report hashes.

```sh
set -eu
umask 077
private=/private/path
mkdir "$private/Reports"
python re/automation/PrincipalReadbackEvidence.py "$private/Evidence/Principal" \
  --dispatch-sha256 07f8dc5052aa5879b6e7d705f7abf941b08f50936e6086b4282fa2f15553fcfe \
  > "$private/Reports/PrincipalReadbackEvidence.json"
for name in P04LicensedSketch CutHistoryEvidence
do
  python "re/automation/$name.py" "$private/Evidence/Cut" \
    --receipt-sha256 42ce3bf770e9429a2d43a95fa5bc04edbc958fcfbb68bcd45ceda8258420a896 \
    > "$private/Reports/$name.json"
done
for name in RectanglePairEvidence FusionP04RelationEvidence FusionCutCenterEvidence
do
  python "re/automation/$name.py" > "$private/Reports/$name.json"
done
```

From the checkout containing the operand comparison, run the following command against the same private directory.

```sh
python re/PairedAdmission20261230/OperandReplay.py --operator-root /private/path
```

Windows and macOS used the same six reports and the original measurements on each host.
They produced the same [2,243 bytes](../../../../../re/PairedAdmission20261230/OperandEvidence.json) with SHA-256 `1c1592370966de65523c2964785f0942789c1aa88e4e79da97fc7de070d40ae0`.
Five separate process runs refused substituted measurements, the wrong relation report, a different reader revision, a linked file and an absent sketch report. Each exited 1 without output.

## Windows control

The first operator attempt used a capacity-one A03 lease. It started a fresh Fusion process on 2026-12-30 at 19:11:03 UTC.
The plan at `207bb542e8` included 43 inputs. Its SHA-256 was `f4d7bd0ea63ea854a61a70ba5566de07e43f207f4846b47bcc8600309c555780` on both hosts.
A [hidden sign-in window](../../../../Gotchas/Research/Workers/Verification/Fusion/FusionTransportCompletion.md) held the process until the application deadline. No control measurement arrived.
The controller recorded `waiting_application` under receipt `ce86b7fdf14133a7a4787c263a923dadb6b92b600bb92eca7d38f14e6bd67320`.
The failed service response had SHA-256 `75a8a4a8c6a636518f69cd2897b0714e33d8b6d31d9d765cd5fe1d458c2a4e63`. Retain that attempt separately.

## Prepare a separate Windows run

Use the [Windows verifier](../../../../../re/automation/WindowsPairEvidence.py) with the complete original capture history.
Its [lineage contract](../../../../../re/automation/CaptureLineage.json) binds the current files to the original commits despite the squash merges.
It checks the tracked modes and blob identities of 130 inputs under the existing migration rules. Only P01–P04 are opened for capture inspection.
It refuses a changed specification, changed archives and quarantined sources.

```sh
python re/automation/WindowsPairEvidence.py prepare --output /private/path/WindowsRun
```

Choose an unused directory outside the checkout. Restrict its parent to the operator.
Record the returned plan, operator and source identities independently.
On the second host, prepare the same revision and compare all three identities.
An operator must verify the [collector](../../../../../re/automation/CaptureTools/PairedCaptures/WindowsSource.py) against the recorded hash before loading it.

At [`2a2874fa60`](https://github.com/TryUniCAD/Kit/commit/2a2874fa603cab179ca8c084ef0535645835c8b3), Windows and macOS independently verified 45 files.
The original 43 inputs and two Windows modules produced plan SHA-256 `78b4752020d507440c8725a9a8d72091bdf23b3b935a2239d01e82f32179d0bf`.
The operator SHA-256 was `712e9a73a9eed7d65e6c3e2d5ad03edb9240480e131cdeb5ec4b59317b219f69`.
A fresh manifest at this revision reproduced all eight prior record outcomes with the same four outstanding Fusion handoffs.

## Capture and verify

Use the licensed application's approved operator interface. The automatic worker retains its existing platform restrictions.
Keep raw input and output in private, separate job directories. Copy only verified files between phases.
Use one exclusive A03 lease per job. Check that the service is idle and that no application session or recovery hold exists before submitting each job.

1. Run the healthy control in a fresh session. Require one body and 30,000 mm³ before continuing. Record the service result and observe process exit.
2. Stage `plan.json` in the first job's new run directory. In a separate empty Fusion process, call `capture(app, directory, plan_digest, expected_build)` with the independently verified plan hash and exact Fusion version. Preserve the four authored baseline archives, measurements and receipt under `phase-a`.
3. Require a complete result, healthy controls and confirmed exit of that exact process. Record the Phase A measurements SHA-256 independently.
4. Stage the identical plan and complete `phase-a` directory in the second job. Start a fresh process of the same build. Pass the recorded Phase A digest as the fifth argument to `capture`. It reopens, exports and reopens the four new designs, then reads all 30 historical archives. Preserve the complete `phase-b` directory.
5. Check the service result and process exit again. Record the Phase B measurements digest separately. Keep the two process identities, creation times, controls and controller records with the run.

```sh
python re/automation/WindowsPairEvidence.py verify \
  --directory /private/path/WindowsRun \
  --source-revision "$SOURCE_COMMIT" \
  --phase-b-sha256 "$PHASE_B_DIGEST" > /private/path/Verified.json
```

Only use the output after a zero exit. The verifier checks the plan, archive hashes, actual process times, two fresh sessions and both controls in each session.
It checks the sketch inventories in the fresh and historical observations before and after recompute.
The recorded points and curve endpoints must agree, each observed constraint and dimension must have a resolved binding, and the parameter name, driving state and expression must match the measured dimension.
P04 requires 14 boss end-face matches immediately before the sketch and 14 unique boss participants immediately before the cut.
The supporting face at that stage still includes the material removed by the cut.
The SOLIDWORKS post-cut area excludes it. Compare each area at its own history stage.

For the [paired preflight](../PairedEvidenceManifest.md), pin the complete normalized result including its final newline.
Keep the original handoff and this independent Windows run separate.
Automatic qualification, native conversion acceptance and aggregate Fusion loader diagnostics remain outside this procedure.
