# Inspect manager failures in a folder decision

When a folder source fails in the configuration manager, use the existing
`read_folder_record` worker with `--diagnose-folder-manager` to investigate
the cause. Add the option to that worker's argument list before scheduling.
Changing the command changes its fingerprint. Confirm the selected job, source
roster, reader revision, exposure history, stop state and worker pins before
an authorized retry. Keep the attempt manifest and the result and decision
hashes. The option grants no access to additional inputs.

The worker checks custody and the source digest first. Only the ordinary
manager's unsupported schema 1 pair or component-body exception starts
the diagnostic. It uses the same manager bytes and a separate object map.
The [manager replay](../../Rules/ManagerPairReplay.md) may also inspect
the [appearance row](../../Rules/ManagerAppearance.md). It never replaces
the ordinary graph or supplies folder records.

## Read the result

Find the affected source in `Decision.json` under `refused`. The
`manager_pair` object records the manager digest and one of two outcomes.

- `diagnostic_only` records the end of the manager, pair slots, offsets
  and words. The component-body path also reports appearance references.
- `held` records why the diagnostic could not establish the layout.

The source remains refused in either case. The decision stays unresolved,
the job returns `waiting_evidence`, and the gap remains open. A diagnostic
change can affect the decision digest and refusal list while the finding
digest stays unchanged. Compare the refusal lists by source. Neither result
establishes field semantics, an ordinary reader repair or native acceptance.

## Verification

On Windows, synthetic manager streams exercised the SDK from reader
`4e408c4ebe`. The pair-only replay reached byte 1238 and the appearance
replay reached byte 1562. Both checked two pair rows. The ordinary reader
raised its original exception with and without the option. A separate SDK
at `9d5e68fd35` lacked a required layout module and held the appearance
diagnostic while preserving the original exception.

A second exercise used the SDK container writer and reader to wrap and
parse both generated manager streams. The scheduler ran the worker twice
on the same two synthetic archives, first without the option and then
with it. Both attempts published two refusals and zero folder records.
The comparator at `0e2619a35` verified all six input digests. The refusal
details changed, the finding stayed the same and repair credit stayed
false. The exercise used a pinned subset of the SDK, synthetic ranking,
selection and custody records, and a stub that blocked recipe lookup.
No original part or unseen case was opened.
