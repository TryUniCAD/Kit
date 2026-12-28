# Exercise the decision comparison command

Run `python -I -B re/automation/InferenceGrid/Authoring/Independent/CheckDecisionComparison.py` from the research checkout. The command builds synthetic before and after decisions in temporary storage and invokes the comparator in separate processes. It needs no scheduler, CAD installation, or access to original files.

The process smoke passed with changed capture references and distinct worker fingerprints. It checked the absence of repair credit, input preservation, refusal of a dependency-only change, all six stale digest controls, invalid or missing arguments and protection of an occupied output.

For folder decisions, the exercise checks [unchanged, updated and cleared refusals](FolderRefusalChanges.md) separately from the finding.

Use [the comparison guide](CompareDecisionPair.md) for a pair of real attempts. This exercise cannot establish source eligibility, a successful retry or closure of a gap.
