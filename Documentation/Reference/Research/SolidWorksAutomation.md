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

## Status on 26 December 2026

This section is a dated snapshot. The [step register](AutomationSteps.md) records the status of individual steps.

The complete process has not run from start to finish.
No result has native SOLIDWORKS acceptance.

| Part of the plan | Evidence | Missing |
| --- | --- | --- |
| Run unattended on Windows | A scheduled task runs the offline gap supervisor. It started again without help after a computer restart on 25 December. | A run that crosses all stages |
| Rank gaps in unseen parts | The supervisor ranks gaps from an intake folder. It holds 60 gaps from 32 exposed training parts. | An unseen part |
| Design and queue experiments | A worker designs experiments for waiting gaps, and the registry can capture them. The checks pass. | Deployment. The path is not enabled. |
| Capture measurements | 203 recipes ran and none is held. | Captures that the waiting gaps ask for |
| Learn rules | 70 recipes passed scoped learning checks. | Three partial recipes, and general rules for most features |
| Use models | The capture pipeline diagnoses and repairs failures with models. A link sends gaps through the same dispatcher within a call budget and records level, calls and cost. | Deployment of the link and the records, and a level 3 route |
| Generate reader changes | A tool turns a proven rule into a checked reader patch. | It accepts one rule, which the reader already has |
| Generate writer changes | None | Write rules, constructors and acceptance |
| Validate on unseen cases | Projected-curve parent links passed on four reserved designs, after an earlier reserved test failed. | A second feature family, and a retry of an original unseen part |
| Prove part conversion | None | Reader and writer acceptance |
| Demonstrate the complete process | None | All items above |

The registry outcomes are 70 learned, 128 read, 3 partial, none held and 2 captured for study.
These outcomes measure different depths. Do not add them to report a percentage of automation or conversion.

`sk-linear-pattern` waits for #801. `surface-planar` needs a check that compares references. The reader does not list all parents of `surface-cut`.

### Differences between the plan and current practice

- **Two systems run separately.** The capture pipeline and the gap supervisor now use the same reader revision. They still use different stores.
- **Deployments are ahead of review.** The live owner and reader revisions combine several open pull requests.
- **Automatic repairs depend on two delivery branches.** The pipeline builds owner repairs on `codex/sw-owner-evidence` and publishes reader repairs to `codex/sketch-radius-scalars`. When an operator deploys a newer revision without advancing the branch, the pipeline cannot deliver its repairs.
- **A push can close a pull request.** GitHub marks a pull request as merged when its commits reach its base branch. This happened to #784, #788, #792, #796 and #798. Their content is in #749.

### Delivery

The automation is not on `main`. These pull requests contain it.

| Content | Pull requests, in merge order |
| --- | --- |
| Research automation and capture pipeline | #766 to #772, #600, #773 to #776, #749 |
| Pattern relation check | #801, after #749 |
| Repair limit, reader repair base and usage records | #781, #790, #794, after #749 |
| Gap supervisor and its workers | #757, #763, #779, #782, #785, #789, #803 |
| Experiment design, model link and rule to reader patch | #791, #795, #793, after the gap supervisor |
| Reader changes | #764, #612, #751, #787, #797, #802, #799, #804, #806 and separately #756 |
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
2. **Close the partial recipes.** Compare references as well as numbers, and deploy the pattern relation check.
3. **Enable experiments.** Deploy the experiment design and intake. Capture what the waiting gaps ask for and return each result to its gap record.
4. **Enable model repairs for gaps.** Deploy the link with a call budget. Record level, calls and cost for each task.
5. **Extend rule to reader patches.** State the typed source path of each rule as data, so that rules for lengths and directions can be written.
6. **Repeat the cycle on a second family.** Use reserved cases and no hand edits between stages.
7. **Validate an unseen part.** Start from one intake file and finish with a retry of that file.
8. **Measure executors.** Report verified outcomes, calls and cost for each level. Then revise the target shares.
9. **Write parts.** Build the generative writer from proven rules and qualify it in SOLIDWORKS.
10. **Prove unattended operation.** Run all stages across several task boundaries and a computer restart without duplicate attempts.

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
