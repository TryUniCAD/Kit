# Apply reviewed rules during a strict working read

In a trusted working profile for `RunSolidWorks.py`, set `reader.reviewed_rules`
to the absolute directory containing the existing `Knowledge.sqlite3`. Omit the
setting for the original reader. Manifest-only runs refuse the setting.

The [roster](ReviewedRuleRoster.md) checks each candidate with the blind evidence
policy. The working reader runs the [same binding](../Rules/SharedReadRuleApplication.md)
as replay against matching parts. Unknown source conditions, ambiguous owners,
overlapping targets and conflicting fields prevent publication of a strict result
for that part. A fallback remains partial. Only absent fields can change. Added
values must survive typed document construction, validation and serialization.

`Output/Documents.json` records the roster and its holds. Each strict part receipt
records the source and baseline hashes and application evidence under
`reviewed_read`. The usual document digest identifies the resulting document.
The strict checkpoint includes the roster digest. A changed roster invalidates
the checkpoint. Publication checks the roster again under knowledge and gate
history read locks. Use the terminal document index to determine completion.

The research reader still requires reviewed bindings. It cannot infer a new
binding from a discovered pattern. It does not update the SDK, prove closure,
authorize writing or establish native acceptance.

## Verification

A separate Windows process at 2db9739503 exercised a nonempty roster
using synthetic source observations and a synthetic document. The gate
admitted one direction rule. The working read added the vector (1, 0, 0)
and published the terminal index. Suspending the rule invalidated that
roster and blocked a second publication. A fresh read applied zero rules.
This checks withdrawal behavior without claiming a real blind evaluation.

A Windows process read the tracked P03 baseline with reader `1a79a30326` and
resumed both the default and empty-store configurations. All four strict results
matched, including the document hash and empty hold set. Separate synthetic
checks exercised candidate selection and shared field application. The P03 check
does not demonstrate a real newly eligible rule filling a missing field.

For unattended use, see [reviewed gap workers](../Rules/ReviewedGapWorkers.md).
