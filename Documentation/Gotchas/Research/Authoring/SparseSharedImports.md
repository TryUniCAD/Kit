# Sparse merges can remove shared research imports

A one-off restore of tracked Python helpers outside a cone sparse specification
makes a planner run work temporarily. A later merge or sparse expansion reapplies
the specification and can remove those helpers again. The authoring planner still
imports shared Fusion study modules even when preparing only SOLIDWORKS cases.
The resulting import failure occurs before planner assertions or native startup.

This task converted only its isolated worktree to non-cone sparse rules, preserved
all existing patterns, and added direct/recursive `re/Fusion/Study` Python patterns.
A missing-import precheck now throws before launching tests. A full checkout is
another supported choice when sufficient space is available. Do not repair this
by repeatedly restoring out-of-cone files or by changing shared/global Git settings.

[The combined process receipt](../../../../re/automation/Acceptance/CatalogueFillet/CombinedProof.json)
retains both setup failures and the successful 22-case planner/controller/compiler
boundary. These are checkout/test setup facts, not native CAD failures.
