# Hand an empty phase directory to the writer observer

The sequence runner reserves a fresh directory for each callback. An owner that already holds the required admission can pass that directory to `ObserveEncoderRoundTrip.run_phase` with `precreated=True`. The default path still creates a directory itself. No new command launches a process automatically.

The optional path must be absolute, canonical, empty and free of links and reparse points throughout its parent chain. Request creation remains exclusive. The caller must protect the directory from concurrent replacement and maintain the existing owner, stop, budget and native process controls. The option provides no admission by itself.

## Verification

A Windows Python 3.14.6 subprocess exercise used a synthetic worker with the original parent launch, logging, hashing and custody code. Nineteen cases covered ordinary and reserved paths, wrong directory types, redirected targets, concurrent launch attempts, worker failure and changed requests. Two callers on one empty directory started one worker. The exercise used the base interpreter to compare process IDs directly. No native application ran.

See the [directory ownership note](../../../../Gotchas/Research/Encoder/Dispatch/ReservedPhaseDirectory.md).

See [owner dispatch](WriterParentBridge.md) for admission through observation acceptance.
