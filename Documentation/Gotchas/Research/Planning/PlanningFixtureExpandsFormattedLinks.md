# Planning fixtures expand formatted links

## Expectation

A formatted `Links.json` below the fixed 160,000-byte source limit should remain available to the planning-review process.

## Actual behavior

The mirror publication measured 159,176 formatted bytes, but `json.dumps(indent=2)` expanded the same values to 160,312 bytes. The real planning fixture adds its own boundary text after that expansion. CI therefore refused complete source input before testing prompt capacity.

## Workaround

Measure the fixture serialization as well as the maintained file. Keep concise task and scope crosslinks in `Links.json`; retain full task, revision and evidence details in the linked owning register. Preserve all unrelated claims, dependencies and acceptance gates.

Commit the regenerated baseline before running the process check. Uncommitted task-label changes also alter generated diagrams relative to the fixture's committed base, so they do not represent the intended small planning mutation.

Do not raise the source or prompt limit, omit source records, change the generator or weaken the process assertions.

See the [mirror compatibility repair](../../../Changes/Fusion/Readers/FusionMirrorCompatibilityContracts.md) and [fixture](../../../../tests/Policy/GeneratedCoverage/GeneratedBudgetTests.py).
