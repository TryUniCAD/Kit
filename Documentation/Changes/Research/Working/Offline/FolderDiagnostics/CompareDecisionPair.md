# Compare two diagnostic decisions

Run `python -B re/automation/InferenceGrid/Authoring/Independent/CompareDecisionPair.py --help` for the complete argument list. For each of `before` and `after`, supply the decision, result and manifest paths and their independently retained SHA-256 digests. For example, pair `--before-decision` with `--before-decision-sha256`. Use an unused private `--output` on a filesystem that supports hard links.

The manifest carries the scheduler's `job`, exact `basis`, and the two SHA-256 strings `fingerprint` and `dependencies`. Keep this evidence when scheduling. The decision alone cannot reconstruct it. Provide complete source rosters. Both results must identify their corresponding decision digest. The logical job must remain the same except for the worker pin and optional rerun count. The two worker fingerprints must differ. A change to dependencies alone does not establish a different worker.

The report records changed findings, tools, capture references and refusals. It reads no archive or embedded path and cannot establish execution, current eligibility or a repair. An earlier failure with no decision cannot be compared.

A synthetic process exercise covered changed findings, a dependency-only change, a mismatched dependency, altered sources, a wrong digest and exclusive output. Two synthetic attempts produced by the scheduler with different worker revisions compared as unresolved with unchanged findings. An unchanged wake created no third attempt. The exercise used a substitute folder reader and established no native acceptance.

See [Exercise the decision comparison command](CheckDecisionComparison.md).

See [Compare folder reads across a retry](CompareFolderRefusals.md).

Check [refusal changes by source](FolderRefusalChanges.md) even when the finding stays the same.
