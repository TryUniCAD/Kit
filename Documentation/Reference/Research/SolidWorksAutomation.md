# SOLIDWORKS part automation plan

## Purpose

This plan describes how Kit learns to read SOLIDWORKS parts that it has not seen before.
It supplements the [neutral-first plan](AutomationPlan.md), which defines the shared contract and the Fusion route.
If the two plans conflict, the neutral-first plan applies.

The goal is one unattended process.
The process receives an unseen part, identifies what Kit cannot decode, designs experiments and learns reusable rules.
It then validates each rule on independent cases and retries the original part.
Each new feature should require less handwritten code.

The [workflow diagram](SolidWorksAutomation.mmd) shows the complete process.

## Implementation on 2 January 2027

The [observatory](https://unicad-kit-observatory.waxyfawn32.chatgpt.site/automation) and diagram count 43 scoped implementations and two partial steps.
The snapshot includes open PRs. Green means implemented within the stated scope.
Five of eleven roadmap criteria have scoped evidence. Six remain open.
The arrows show intended handoffs. End-to-end native acceptance remains open.

| Step | Implementation | Evidence and limits |
| --- | --- | --- |
| Learn numeric encoder rules | [#1047](https://github.com/TryUniCAD/Kit/pull/1047) | Learned the width scale from 40 and 44 mm and predicted 41 mm without a supplied rule or donor bytes. Ambiguous and contradicted rules stay held. General layout synthesis is outside this scope. |
| Compile unfamiliar profiles | [#1048](https://github.com/TryUniCAD/Kit/pull/1048), [#1060](https://github.com/TryUniCAD/Kit/pull/1060) | Generated six-line sketches and forward and reverse rail probes offline. Unsupported signatures, topology changes and unmeasurable solid sections stay held. |
| Queue outstanding experiments | [#1049](https://github.com/TryUniCAD/Kit/pull/1049), [#1065](https://github.com/TryUniCAD/Kit/pull/1065), [#1066](https://github.com/TryUniCAD/Kit/pull/1066), [#1067](https://github.com/TryUniCAD/Kit/pull/1067), [#1068](https://github.com/TryUniCAD/Kit/pull/1068), [#1069](https://github.com/TryUniCAD/Kit/pull/1069) | Synthetic captures returned only training saves to the missing primitive and incomplete control gaps. Restart kept four charges. Unbound drafts stay held. Native returns remain unverified. |
| Which rule is needed? | [#1050](https://github.com/TryUniCAD/Kit/pull/1050), [#1070](https://github.com/TryUniCAD/Kit/pull/1070) | Generated guards restored both two-direction saves, preserved offset and thin-wall reads and refused four unsupported conditions. No new rule was promoted. |
| Generate donor-free parts | [#1058](https://github.com/TryUniCAD/Kit/pull/1058) | Two sweeps and two chamfered bosses match independent native edit, rebuild and reopen records byte for byte. Eight other designs including three patterns still need measurements. |
| Do all parts and bodies pass? | [#1051](https://github.com/TryUniCAD/Kit/pull/1051) | Per-part comparisons cover disjoint planar bodies. Unsupported geometry stays held. Independent multi-part regression evidence is pending. |
| Any verified closures? | [#1052](https://github.com/TryUniCAD/Kit/pull/1052) | Aggregate original closures across verified jobs in the same pinned ranking pair. Retries and unverified repairs do not count. A multi-job return is pending. |
| Choose model effort | [#1053](https://github.com/TryUniCAD/Kit/pull/1053) | Authorized gap work can escalate through high effort within call and cost caps. A live escalation run is pending. |
| Run six writer stages | [#1054](https://github.com/TryUniCAD/Kit/pull/1054) | An approved observation provider can execute six charged stages with a separate final control. The live run requires an owner permit. |
| Did all originals pass C1 to C11? | [#1044](https://github.com/TryUniCAD/Kit/pull/1044), [#1056](https://github.com/TryUniCAD/Kit/pull/1056) | On drain, the supervisor can run the completion assessment against independently pinned evidence. Incomplete bundles stay held. Native proof is pending. |
| Hold the affected part | [#1057](https://github.com/TryUniCAD/Kit/pull/1057) | Recoverable part intake failures stay held across restarts. Independent parts can proceed. Shared faults still stop the batch. |

The assessment records part and body losses, evidence hashes and blockers. The supervisor carries its verdict and report digest. Independent native proof is pending.

## Historical status on 27 December 2026

The automation team tracked **SW-AUTO-PIPELINE** in [PR #902](https://github.com/TryUniCAD/Kit/pull/902).
The [evidence dashboard](../../Changes/Research/Automation/AutomationEvidenceDashboard.md) links the implementation and verification records.

**Next milestone — validate a second feature family on unseen cases and retry the original files.**
Ten of seventeen roadmap milestones have evidence. That count tracks delivery steps.
It does not measure how much of a part Kit can convert.

At the 26 December 23:58 UTC handoff the Windows supervisor tracked **33 parts**.
It had completed **52 investigations** and was waiting for evidence on **27**.
Twenty of those stopped on the same body record, `moCompSolidBody_c` schema 1.
All 20 folder jobs include the same four training saves in their source lists.
A separate diagnostic reached byte 2380 of the resolved features stream on those four saves.
The ordinary reader still stops. The diagnostic does not establish one cause for every job.

### Offline evidence added on 27 December

See the [dashboard change record](../../Changes/Research/Automation/AutomationEvidenceDashboard.md) for the scope of these checks.

- **Independent checks.** The owner exercise matched 618 input paths. A linked freeze rejected unlisted reports, receipts and checkpoints. The supervisor withheld eligibility when retained evidence changed. A real run still needs a trusted training inventory, a current exposure store and permission for independent capture.
- **Original files.** Six synthetic originals matched by source hash. The scheduler recorded two worker versions and skipped an unchanged retry. The comparison found no improvement. No original repair has earned credit from this exercise.
- **Reader generation.** The midplane generator emitted a patch for a synthetic reader. One supported example changed both projections. Five out-of-scope examples retained their previous codes. The rule remains based on disclosed inputs.
- **Writer.** Offline checks covered six dispatches, eight decisions, two builds and 278 numeric comparisons. The accounting check matched all six charges to the journal. Native measurement, write verification and owner review remain outstanding.
- **Recovery.** The rehearsal staged a configuration and exposure backup from one checkpoint. A separately valid substitute failed the pairing check. Live recovery still needs reconciliation of later changes.

### Progress by stage

| Stage | Evidence | Work remaining |
| --- | --- | --- |
| Intake and scheduling | The scheduled operator ran 18 offline investigations in three windows. Restart recovery and selection are live. | Demonstrate the full sequence across a restart. |
| Experiments | The supervisor designs and queues experiments. The shared capture owner has separate controls. | Route a real request through capture and return. Keep reserved cases separate from training. |
| Registry | Of 203 recipes, 72 qualified for scoped learning, 129 reached structural reading and 2 reached capture only. Zero remained partial. | Generalize the rules and check references as well as numbers. |
| Model repairs | One Terra call settled. The proposed repair made no change and earned no credit. Two calls remain reserved for an interrupted attempt. | Reconcile the reservation. Cost estimates use reference rates. Actual billing is unknown. |
| Reader | Two reviewed bindings passed synthetic application and withdrawal checks. The P03 training read responded to a changed rule store. | Deploy the integrated reader and demonstrate a real improvement on identical original bytes. |
| Independent checks | Four reserved projected-curve designs passed earlier. The new direction check covers six signed axes at two depths in simulation. | Verify a private cohort with real measurements and rerun regressions. |
| Writer | The six-phase research path requires a final control after the fresh reopen. The earlier five-phase packer cannot attest to this sequence. | Generate the full supported part from proven rules and measure real edits and reopens in SOLIDWORKS. |

No complete part conversion has earned native acceptance. See the [step register](AutomationSteps.md) for individual steps.

### Differences between the plan and current practice

- **Two systems run separately.** The capture pipeline and the gap supervisor now use the same reader revision. They still use different stores.
- **Deployments are ahead of review.** The live owner and reader revisions combine several open pull requests.
- **Automatic repairs depend on two delivery branches.** The pipeline builds owner repairs on `codex/sw-owner-evidence` and publishes reader repairs to `codex/sketch-radius-scalars`. When an operator deploys a newer revision without advancing the branch, the pipeline cannot deliver its repairs.
- **A push can close a pull request.** GitHub marks a pull request as merged when its commits reach its base branch. This happened to #784, #788, #792, #796 and #798. Their content is in #749.

### Delivery

Use these pull requests to locate work. Check each current head and its dependencies before release.

| Content | Delivery references |
| --- | --- |
| Research automation and capture pipeline | #766 to #772, #600, #773 to #776, #749 |
| Pattern relation check | #801, after #749 |
| Repair limit, reader repair base and usage records | #781, #790, #794, after #749 |
| Gap supervisor and its workers | #757, #763, #779, #782, #785, #789, #803 |
| Experiment design, model link and rule to reader patch | #791, #795, #793, after the gap supervisor |
| Reader changes | #764, #612, #751, #787, #797, #802, #799, #804, #806 and separately #756 |
| Capture process identity | #755 |
| Gap repair, accounting and recovery | #812, #815, #816, #818 to #820, #823, #825, #831, #836 to #838 |
| Reviewed rules and original replay | #821, #824, #827 to #830, #835, #840 |
| Experiment controls and reader diagnostics | #822, #839, #844 to #848, #850, #851, #855, #858 |
| Independent evidence and direction checks | #832, #833, #841, #843, #849, #852, #856, #859, #861, #863 |
| Writer preparation, comparison and replay | #826, #834, #842, #853, #854, #857, #860, #862, #864 |
| Frozen training history, qualification and report publication | #880 to #883, #888, #889, #896 to #898, #901 |
| Exposure backups and configuration rehearsal | #865, #871, #884, #887, #890 |
| Training diagnostics and original source matching | #875 to #877, #886, #892, #900 |
| Writer custody, rebuilds and preflight | #867, #869, #872, #874, #879, #885, #891, #893, #895, #899 |

Direction preflight in #863 requires both the settlement exporter in #856 and the capture handoff in #861.
For the writer, #860 collects the first four observations before issuing the reopen request.
Use #864 to check a separate control after the reopen. Keep write verification pending until native acceptance.

## Who does what

Use deterministic programs for repeatable operations and for every acceptance decision.
Use a model only when the available operations leave a question that needs judgment.
A routine case should run without a model call.

| Responsibility | Deterministic work | Model work |
| --- | --- | --- |
| Capture | Compile recipes, vary inputs, schedule, measure and save | Design a new control or resolve a repeatable authoring failure |
| Inspect | Read objects, parameters, history and references with a pinned reader | Investigate unsupported structures |
| Compare | Compare repeat saves, controlled edits, encodings and graph links | Separate competing explanations and design a test for each |
| Verify | Check measurements, rules, controls, regressions and reserved cases | Investigate failures without weaker acceptance |
| Remember | Preserve plans, receipts, hashes, exposure history and rules | Explain unresolved questions and the evidence they need |

These responsibilities belong to one system.
Do not add another scheduler or evidence store.
Keep one supervisor in charge of each native application.

## How to choose an executor

First ask whether existing tools can perform the required experiment.
Count what the tools can create, vary, measure and verify.
Recipe counts include variations of the same strategy.
If one measurement is missing, add that measurement and reuse the other operations.

The supervisor selects the least expensive capable level.
It uses the task type, available evidence, previous failures and remaining budget.
The shares are planning targets that need measurement. They are not quotas.

| Level | Target share of tasks | Scope |
| --- | ---: | --- |
| 0 · Deterministic | 90% | Search, classification, planning, capture, comparison, reports and acceptance |
| 1 · Lightweight model | 7% | Unfamiliar errors, simple discrepancies and simple experiment proposals |
| 2 · Strong model | 2.5% | Tests between rival explanations, ownership, failed verification and shared operations |
| 3 · Highest reasoning | 0.5% | Loader behavior, new serialization, difficult geometry and contradictions across families |

1. Try the supported deterministic operations.
2. If judgment is needed, send the smallest useful evidence packet. Include the question, the pins, the prior attempts and the resolving check.
3. Keep reserved cases out of the model context.
4. Escalate only when the next level can answer a specific open question. More reasoning cannot replace a missing measurement.
5. Return each proposal to deterministic checks. A model cannot approve its own output or weaken a check.
6. Record the task, level, calls, cost, elapsed time, retries and verified outcome.

Automate a repeated judgment when a shared operation is more reliable or costs less than the expected calls.

## Cycle

Each stage records its inputs, revision, result and next action, so that a restart can resume.

1. **Discover.** Record the part digest and the original failure. Rank unknowns by the number of files and feature families that they block. Check prior evidence and open work.
2. **Plan.** Change one input at a time. Include repeats, negative controls and misleading alternatives. Reserve independent cases before learning. Compile the experiment before it is scheduled.
3. **Collect.** Reuse a measurement only when the request, inputs, build, scope and evidence match. Otherwise capture under supervision with healthy controls before and after. Measure creation, edits, rebuild, save and fresh reopen.
4. **Infer.** Separate save noise from meaningful changes. Compare typed objects, references, parameters and derived values. Test rival explanations against loader evidence. A correlation remains a hypothesis.
5. **Describe.** Record the owner, type, encoding, units, conditions, references, versions, evidence, counterexamples and supported direction.
6. **Implement and verify.** Express the rule with existing code when possible. Freeze the candidate before the reserved cases are opened. Run regressions and retry the original part.

### Reader check

Compare values, ownership, relationships, constraints and history with independent native measurements.
Reject missing or additional dependencies, even when the changed reference is correct.
Report field, feature and document results separately.

### Writer check

Generate every byte from the model and understood rules.
Never replay donor blocks, captured values or offsets from one document.
Check independent native open, edit, rebuild, save and reopen.
Production conversion must run without a CAD application.

The [CAD success criteria](../Operations/CadSuccessCriteria.md) and the [reverse-engineering instruction book](../../../re/Playbook/README.md) apply to every stage.

## Holds and repairs

Hold only the affected item and continue independent work.
Record the evidence that would release the hold.
Do not repeat an attempt against unchanged evidence.

Keep repairs subordinate to learning.
A repair, a successful compile or a green check earns no decoding credit.

### Repair limit

The repair dispatcher counts model repair runs for each recipe.
It holds a recipe after 16 runs.
The allowance is renewed only when the recipe reaches a later stage than before.
An operator can release a recipe after new evidence.

## Next steps

1. **Validate unseen cases.** Freeze the rule and reader, reserve private cases before exposure and keep measurements with the independent owner. Check the exact receipts and regression controls. A failed or interrupted observation consumes its reservation.
2. **Retry the originals.** Reread the same source hashes with the admitted rule. Compare feature history, parameters and links. Reject apparent improvements caused by missing evidence or regressions.
3. **Resolve remaining gaps.** Start with the shared folder record. Establish its owning stream and return boundary before extending the reader. Continue independent work on other gaps.
4. **Finish the part writer.** Generate every byte from the model and proven rules. Check actual controls before and after the edit and fresh reopen.
5. **Prove lossless parametric conversion.** Verify the whole part against the CAD success criteria.
6. **Exercise deployment and recovery.** Restore matching configuration and revision pins without losing charges, claims or exposure history.
7. **Deliver the reviewed changes.** Follow the protected merge queue when authorized. Research can proceed on pinned branches before merge.
8. **Demonstrate the full unattended process.** Follow one original from intake to successful retry and show continued progress through holds and restart.

Fusion, assemblies and drawings remain deferred.

## What counts as progress

Report these results separately.

- New reusable rules
- Previously unseen files that improved
- Remaining unknowns and regressions
- Manual interventions
- Repair runs for each verified improvement

Capture, structural reading, field learning and native acceptance are different results.
An empty queue means only that no work is pending in that run.

## Related information

- [Neutral-first automation plan](AutomationPlan.md)
- [Implementation steps](AutomationSteps.md)
- [Research supervisor](ResearchSupervisor.md)
- [SOLIDWORKS capture authoring](SolidWorksCaptureAuthoring.md)
- [Research method](Methodology.md)
