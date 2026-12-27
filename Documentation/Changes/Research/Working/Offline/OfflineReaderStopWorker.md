# Offline reader stop worker

`ReaderStopWorker.py` investigates an `investigate_reader` job from
`GapProgress.py` with a pinned, read-only reader. It names where the reader
stops and offers a hypothesis. It keeps the gap open, claims no fix, never edits
the reader and never calls a model.

## Behavior

- Admission checks names, canonical paths, regular-file type, the Git index,
  corpus splits and exposure reservations before opening a working part.
- An exact stream offset comes only from a matching `RAISE` event with a live
  cursor and one matching stream. Anything else stays `unresolved`.
- Comparison parts record how often they reached and failed the same guard. A
  part that never reached it is reported as an absence control.
- Reports are staged and published together. An interrupted run can be repeated
  with the same destination and may leave a hidden `.pending-` directory.

## Use

Configure it as the `investigate_reader` worker, or run it directly:

```sh
python -B re/automation/InferenceGrid/Authoring/Independent/ReaderStopWorker.py \
  --reader-root READER --reader-revision REVISION --output NEW_FOLDER \
  --source PART.SLDPRT --reason 'origin chain profile'
```

Pass `--exposure-store DB` when a reservation store is in use.

Pass `--intake STATE` when the queue ranks a watched folder. Those parts are not in
the repository, so without this option the worker refuses every one of them. `STATE`
is the `intake.state` folder in the gap configuration. The worker then reads only the
copies in `STATE/Parts` that `Current.json` lists. It refuses a part when:

- any name it arrived under, or its hash, is reserved
- the exposure store reserves it
- its bytes differ from its hash or equal a reserved part in the repository

## Verification

`CheckReaderStops.py` passed 15 of 15 on Windows with reader
`1a79a30326a9d241f4a913b9d3ac23ccf77114a8`, on gaps ranked from 27 tracked parts. It
kills a worker and a supervisor, refuses reserved parts before they are opened,
compares repeated reports byte by byte and covers the intake rules. Before the intake
rules were added, 12 of 12 passed on Linux and macOS.

On a copy of a real Windows queue of 32 intake parts, the worker refused all 28 reader
gaps without `--intake`.

## Limitations

It has not run on unseen parts. A cause is a hypothesis, and
nothing here establishes native acceptance.

See [Delete Face input tracing](FaceOwners/DeleteFaceReferenceTrace.md) for typed selection and fallback events.
See [copied reference tracing](CopiedReferences/CopiedReferenceTrace.md) for copied runs in the pinned reader's timeline.
