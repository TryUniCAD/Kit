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

## Status on 24 December 2026

This section is a dated snapshot. The [step register](AutomationSteps.md) records the status of individual steps.

The complete process has not run from start to finish.
No result has native SOLIDWORKS acceptance.

| Part of the plan | Evidence | Missing |
| --- | --- | --- |
| Run unattended on Windows | A scheduled task runs the offline gap supervisor. It recovered after a forced stop. | A computer restart test |
| Rank gaps in unseen parts | The supervisor ranks gaps from an intake folder. It holds 62 gaps from 32 exposed training parts. | An unseen part |
| Design and queue experiments | The registry compiles 202 recipes. A tool freezes requests for 12 direction captures. | An automatic path from a gap to a capture |
| Capture measurements | 187 of 202 recipes have usable captures. | 15 held recipes |
| Learn rules | 61 recipes passed scoped learning checks. The catalogue has 13 numeric rules. | General rules for most features |
| Use models | The capture pipeline calls repair models. | A model route in the gap supervisor, and records of model use for each task |
| Generate reader and writer changes | The repair path verifies and integrates scoped capture and reader changes. | Changes that start from a learned rule, and writer changes |
| Validate on unseen cases | Projected-curve parent links passed on four reserved designs, after an earlier reserved test failed. | A second feature family, and a retry of an original unseen part |
| Prove part conversion | None | Reader and writer acceptance |
| Demonstrate the complete process | None | All items above |

The registry outcomes are 61 learned, 108 read, 16 partial, 15 held and 2 captured for study.
These outcomes measure different depths. Do not add them to report a percentage of automation or conversion.

### Differences between the plan and current practice

- **Two systems run separately.** The capture pipeline and the gap supervisor use different reader revisions and different stores.
- **Repairs exceeded learning.** Two boundary recipes used 1,023 of 1,803 repair runs and remain held. A [limit for each recipe](#repair-limit) now applies.
- **Model use is not measured.** No record shows how many tasks each executor level completes.
- **Work waits for model access.** Repairs stop when the provider reaches its usage limit.

### Delivery

The automation is not on `main`. These pull requests contain it.

| Content | Pull requests, in merge order |
| --- | --- |
| Research automation and capture pipeline | #766 to #772, #600, #773 to #776, #749 |
| Gap supervisor and its workers | #757, #763, #779 |
| Repair limit | #781, after #749 |
| Reader changes | #764, #612, #751 and separately #756 |
| Capture process identity | #755 |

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

Complete these steps in order. Continue independent work when a step waits for access or review.

1. **Deliver.** Merge the pull requests listed above, so that both systems start from one reviewed base.
2. **Use one reader.** Pin the capture pipeline and the gap supervisor to the same reader revision. Record the deployed revisions together.
3. **Connect the systems.** Send each eligible gap to the experiment planner or the existing repair path. Return the result to the same gap record.
4. **Close held work.** Score the 12 direction captures. Run the reader-stop worker on its 28 gaps. Resolve the other 16 gaps that need work and the 15 held recipes.
5. **Repeat the cycle on a second family.** Use reserved cases and no hand edits between stages.
6. **Validate an unseen part.** Start from one intake file and finish with a retry of that file.
7. **Measure executors.** Report verified outcomes, calls and cost for each level. Then revise the target shares.
8. **Prove unattended operation.** Cross several task boundaries and a computer restart without duplicate attempts.
9. **Write parts.** Build the generative writer from proven rules and qualify it in SOLIDWORKS.

Fusion conversion, assemblies and drawings follow part reading and writing.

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
