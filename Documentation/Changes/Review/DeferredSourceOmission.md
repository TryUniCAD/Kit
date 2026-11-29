# Defer source omission until generated coverage

PR #409 previously discarded snapshots while collecting files.
That happened before verified generated outputs were replaced with compact reconstruction receipts.
An omitted generated file could retain a 40,000-character patch and displace a later complete snapshot.
Reclaiming the generated patch afterward could not restore the discarded snapshot.

Collection now retains the bounded set of source snapshots.
Final fitting applies trusted generated reconstruction first, then removes redundant patches, then explicitly omits complete sources if needed.
Related caller context uses the remaining encoded space after each fitting pass.
The unchanged limits remain forty changed paths, 160,000 bytes per snapshot and 900,000 encoded context bytes.
Unsupported or incomplete reconstruction still blocks approval.

The new shared-suite process case uses actual Git objects and the maintained context CLI.
It supplies retained patches, performs both reconstruction passes and adds metadata pressure near the final limit.
It requires complete snapshots, two verified generated receipts and bounded output.
Execution evidence is pending. No model approval or merge-group acceptance is claimed.

Task: `ReviewerPatchBudget`. Delivery: PR #409.
The original owner remains recorded. jdharcourt owns this bounded review repair through the current T3 Codex session.
Native project synchronization is pending because the available credential lacks project scopes.
