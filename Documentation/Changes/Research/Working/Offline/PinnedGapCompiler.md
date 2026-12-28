# Check gap replay cases with the registry owner's compiler

The gap worker and registry owner can use different recipe compilers.
For an offline reader repair, use the reviewed current owner to check every
recorded case before copying any archives. A historical tool tree can identify
an allowed capture source. The historical code never runs.

## Setup

1. Drain pending tickets with the existing configuration first. Keep the old
   configuration for recovery. A ticket stays bound to its original digest.
2. In a separate trusted registry settings copy, preserve output, reader,
   reader revision, guard path and guard digest. Set `owner_repo` to an
   absolute clean checkout and `capture_revision` to the full commit named by
   the guard and stopped or drained summary.
3. For older receipts, optionally set `reviewed_capture_trees` to a map from
   CaptureTools subtree IDs to reviewed ancestor commits in guard history.
   Keep one tool tree per ticket. Membership alone cannot establish compatibility.
4. Set `registry_config` in the repair configuration to the copy and
   `registry_sha256` to its exact digest. Refresh the supervisor's repair
   configuration digest. Direct export and collect use `--registry-sha256`.
   Without owner settings the local compiler remains the default.

The worker checks tracked compiler inputs against Git blobs and imports them
in an isolated temporary directory. The operator must trust the pinned code.
A changed guard or configuration halts use of that binding. Restore the exact
settings to finish an existing attempt. The usual idle interval still applies
after registry changes. No holds, source restrictions or call limits are lifted.

## Verification

A Windows process replay exercised a synthetic inch variant, mixed and
historical tool trees, dirty and hidden edits, guard changes, ticket reuse,
registry resumption and late owner holds. Two training cases also reproduced
with the owner compiler during an offline diagnostic. The replay used no
paid models and establishes neither historical execution nor CAD acceptance.
