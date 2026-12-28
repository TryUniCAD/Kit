# Locate a failed class setup

Run the existing [offline decision worker](OfflineDecisionWorker.md) for
`identify_class`. When setup fails before the first resolved root, inspect
`finding.records[].walk_stop.setup` in the published decision. Identify
the record by its source digest and feature key. Keep the decision, result,
attempt manifest and their digests together.

`stage` identifies where setup ended. The possible stages are `header`,
`configuration`, `part_root`, `manager`, `link`, `snapshot`,
`resolved_context` and `resolved_count`. The final exception type is
`error` and its message stays in `walk_stop.reason`.

Check `configuration_stop` inside `setup` first. The configuration reader
can recover a partial map and continue after an error. When present,
`configuration_error` identifies that earlier exception. The configuration
offset is the cursor position in the configuration stream. Compare
`configuration_counter` with `expected_counter` from the resolved feature
stream. Matching counters alone cannot prove that the typed walk completed.

The worker records only the observations it reached. Earlier versions,
unsupported generations and stops inside a resolved root can lack the
setup object. Sources that fail before record extraction may produce no
decision. The [typed owner requirements](TypedClassAgreement.md) still
apply. The report grants no authority to retry a source or capture a case.

## Verification

Windows scheduler runs with synthetic streams preserved a resolved
matching control and kept the missing manager, truncated header, missing
part root, broken link and combined configuration and manager failures
unresolved. The combined case retained both the truncation at byte 14
and the unsupported schema 1 pair. A separate reader process retained an
observed counter of 3 and expected counter of 4 for the same failure order.

The truncated count fixture lacked a feature span for a scheduler record.
A direct reader process identified `resolved_count` with no completed root.
The exercises used a synthetic model, archive wrapper, headers and body
callbacks, a pinned graph reader and a stub recipe lookup. No original
part or unseen case was tested.
