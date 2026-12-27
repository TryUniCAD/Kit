# A custody check needs a wake signal

A returned roster can fail its custody check after a training receipt or its
request changes, even when the report and roster remain unchanged. A drained
supervisor previously saw no new signal and could retain the old result.
Track current request and training receipt identities in the wake signal, then
run the full custody check before reuse. The signal does not qualify a capture.

See [training return wake](../../../../Changes/Research/Working/Offline/Experiments/TrainingReturnWake.md).
