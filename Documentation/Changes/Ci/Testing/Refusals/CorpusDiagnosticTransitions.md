# Exact Fusion corpus diagnostic transitions

The full corpus check retains its historical baseline. The measured Move/Scale
reader guards from PR #476 refine 18 partial-reader diagnostics. Eleven cases
lack the required seed constraints/dimensions; five Scale and two Move cases
have unsupported history. They remain decoded in partial mode.

`FusionDiagnosticTransitions.json` records every complete before/after record,
including the unchanged path, SHA256, Git blob, outcome and reader mode. The
comparator requires the pinned baseline revision and both manifest identities,
accepts only exact pairs, and reports them separately as `diagnostic_transitions`.
Every other difference retains exit 3. No production guard or baseline changes.

Evidence: merge candidate `7afadc36603e037e29af6fd5a5bd5e1e18fa4f8a`,
[failed corpus process](https://github.com/TryUniCAD/Kit/actions/runs/47526648148/job/145694900442),
and independent verification of all 18 source hashes and guarded histories.
Process coverage checks wrong diagnostics, altered bytes, strict promotion,
missing/duplicate assets and changed corpus identities. Fresh queue acceptance
is still required. This establishes no native conversion acceptance.
