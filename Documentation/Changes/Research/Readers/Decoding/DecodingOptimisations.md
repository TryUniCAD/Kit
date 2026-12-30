<!--
SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

This SPDX license identifier and copyright notice must not be
removed, altered, or obscured. Doing so is a material breach of
the PolyForm Strict License 1.0.0 and voids all licenses granted
to you under it immediately and permanently.
-->

# Offline decoding optimisations

The research commands now select experiments, search exact formulas, rank dependencies, align object graphs and reduce failing histories.
A transactional cache records artifacts, failures, hits and elapsed time.
The Fusion SDK reuses a document ownership index across fifteen existing consumers.

Use the [maintained plan](../../../../Reference/Research/AutomationPlan.md#offline-decoding-optimisations) for commands, evidence schemas and boundaries.
The original branch used lowercase package paths.
This port uses upstream `convert.Formats.Fusion` and retains current reader behavior and maintained documentation.
It excludes the 948 unrelated historical commits and the previous branch's unrelated documentation and skill changes.

The delivery scope is `DecoderOptimisations` on `codex/decoding-optimisations`, owned by Stephen316 through T3 Code Codex `/root`.
The user explicitly requested one PR against `TryUniCAD/Kit:main` for this bounded delivery.
This instruction overrides the inherited programme placement rule for this delivery only.
Broader programme stages, native authoring, semantic qualification, writer acceptance and vendor proof remain open.

The upstream port passed 55 existing public Fusion SDK checks and four focused process or SDK checks.
One SDK check appears in both selections, giving 58 distinct passing checks.
Steering checks and deterministic planning regeneration also passed.
The previous branch's 419-test result does not establish this port's acceptance.
The initial attempt lacked project access. The [project item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360505589) now records Stephen316 as the owner of the [#612 delivery](https://github.com/TryUniCAD/Kit/pull/612).
The [scoped review](https://github.com/TryUniCAD/Kit/pull/612#pullrequestreview-6552484526) and PR checks passed on [`c7b460520d`](https://github.com/TryUniCAD/Kit/commit/c7b460520d71902959faee15557788ec5b6db850). [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/52631331369/job/162878702213) passed on the identical tree merged at [`ef7614c84c`](https://github.com/TryUniCAD/Kit/commit/ef7614c84c901d04f6be8d4314deadd217ae04fc).
Preserved source notices follow the user's explicit instruction; existing upstream license and notices remain unchanged.

[PR #537](https://github.com/TryUniCAD/Kit/pull/537) closed as superseded. The consolidated branch retains [the exact source tip](https://github.com/TryUniCAD/Kit/commit/fe778c6d71145d98266359a9923d527823321348).
The 58 distinct integration checks passed on implementation `72b1ec4` against upstream base `218701b09`.

The standalone structure CLI confines input and new output files to the current directory or its explicit `--workspace` directory. Existing outputs and paths resolving outside that boundary are refused. Public process checks exercise the two routes, traversal, outside paths and existing outputs; symlink escape is checked when the host permits creating a symlink. This boundary does not sandbox the explicitly trusted predicate executable.

The reduction CLI now requires `KIT_RESEARCH_POLICY_ROOT` to name an operator-controlled directory and `KIT_RESEARCH_PREDICATE_ALLOWLIST` to name a JSON file inside it with exact approved command arrays. Shell executables are refused. This protects the command selection boundary only when the policy and approved programs are protected from untrusted modification; it does not sandbox a trusted program. Process checks exercised an approved command and refused absent or nonmatching policy. [CodeQL](https://github.com/TryUniCAD/Kit/actions/runs/52629892263/job/162868689108) passed on the reviewed revision.

The [predicate trust gotcha](../../../../Gotchas/Research/Decoding/PredicateCommandTrust.md) records the policy boundary.
