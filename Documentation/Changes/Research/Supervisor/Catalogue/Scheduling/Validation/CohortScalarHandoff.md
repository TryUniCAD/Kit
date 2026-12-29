# Cohort scalar history handoff

The cohort owner checks the scalar exposure history used to freeze the baseline
before creating a run directory. Supply all four settings in the owner JSON
when the baseline includes scalar exclusions.

| Setting | Required value |
| --- | --- |
| `scalar_store` | Absolute path to a closed scalar database snapshot |
| `scalar_store_sha256` | Independently retained SHA-256 of that file |
| `scalar_seal` | Absolute path to its matching checkpoint seal |
| `scalar_seal_sha256` | Independently retained SHA-256 of the seal |

Omit all four only for an unbound baseline. Keep the two files unchanged.
The owner records paths and hashes in `ScalarInputs.json` and the hashes in
`Snapshot.json`. Resume with the same settings and original files. A different
history requires a new reviewed freeze and run. Keep earlier records intact.

The owner checks the binding again before a claim and forwards the four values
to the selector's verify command. The supervisor checks prepared snapshots
and returned verdicts against the retained evidence before reporting status.
Keep both checkouts pinned when the selector runs separately.

## Verification

A synthetic two-case process check used a separate selector at `b5b78fd9e5`
and a constructed returned snapshot. With one overlapping save, verification
opened only the disjoint bundle and retained one pending claim. With neither
save set overlapping, it opened both bundles and retained two pending claims.
Both reports were sealed with zero qualified cases because independent reopen
or stock measurements were missing. The supervisor rejected a changed seal.
A separate synthetic admission check replaced the history after memory
approval and recorded zero claims. Its unchanged control reached one claim
before the harness intercepted launch.

These checks used synthetic evidence and exercised no native worker.
They establish neither historical completeness nor unseen-case acceptance.
