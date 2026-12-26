# Diagnose an original paired reader gap

Run `GapDelta.py` to compare previously generated offline evidence for an
exact body-record gap on both original saves. The diagnostic uses Python's
standard library and reads JSON files supplied at invocation.

## Before you start

Prepare baseline and candidate directories with this layout.

```text
Comparison.json
BodyProof/
    <source-sha256>.json
```

Create a trusted baseline pin manifest with `version` set to `1`. Set
`comparison_sha256` to the baseline comparison file's SHA-256. Set
`body_sha256` to an object mapping every source SHA-256 to its baseline
proof file's SHA-256. Calculate the hashes over the original file bytes.

Each comparison contains a `reader` commit SHA, an `index` SHA-256,
`acceptance: false`, and `results` keyed by job. Each job identifies its
`gap`, `receipt`, and two `archives`. Each archive identifies its `file`,
`source` and `document` digests, and profile `checks`. Each profile check
contains `profile_id`, `profile`, `suppressed`, `native`, `decoded`,
`native_plane_parents`, `missing`, `extra`, `plane`, `support_source`,
and `direct_plane_consistent`.

Each body proof binds `pin`, `job`, `gap`, `reader`, and the trace
`report` SHA-256. It contains `target`, `attempts`, `completed_controls`,
`control_count`, `calls`, and `closed`. The target identifies `stream`,
`record_class`, `record_schema`, `record_start`, `stream_offset`, and
`offset`. Attempt and control rows carry the same target fields except
`offset`. They also carry `same_stream`, `outcome`, `end`, and the typed
field count `fields`. Keep target attempts in their original order.

## Run the comparison

Use the trusted checkout and replace the example paths and gap ID.

```sh
python re/automation/InferenceGrid/Authoring/Independent/GapDelta.py --baseline BASELINE --candidate CANDIDATE --baseline-pins PINS.json --gap GAP_ID
```

A positive result requires both pinned targets to close at their original
record locations. Each previously incomplete attempt must return after
consuming bytes in the same stream and report more typed fields. Both
decoded document digests must change. Changed attempts also require new
trace report digests and a different reader commit.

The diagnostic checks all supplied jobs. It refuses roster or source
changes, new missing or extra parents, changed plane or support guards,
reduced total body calls or control counts, and changed sampled body controls.

| Exit | Result |
| ---- | ------ |
| 0 | Both originals meet the diagnostic and all guards pass. |
| 1 | At least one target lacks evidence of closure, or a guard detects a regression. |
| 2 | Evidence is missing, invalid, or differs from a pinned identity. |

The JSON output includes `diagnostic_pass`, per-source observations, and
`acceptance: false`. Use independently produced bundles from a trusted
replay. The comparator checks supplied evidence and its baseline hashes.
It does not run a reader, authenticate trace contents, award dispatcher
repair credit, or establish native CAD acceptance.

## Verification

A Windows process smoke with Python 3.14.6 ran 14 cases over generated JSON
in a temporary directory. The positive pair passed. The smoke rejected a
no-op, one-of-two closure, unchanged typed counts, unchanged document
digest, reused trace digest, reused reader, and a moved target. It also
rejected unrelated parent and body regressions, missing proof, a mismatched
baseline pin, an acceptance flag, and duplicate JSON keys.
An extended synthetic process smoke also rejected reduced total calls in
both a selected save and an unrelated job, with baseline calls of 100 and
candidate calls of 2. Unchanged call counts passed the positive case.

See the [reader stop ticket evidence](ReaderStopTicketEvidence.md) for the
separate export procedure.
