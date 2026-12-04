# Capacity fixtures must include resident reader headroom

## Expectation

A deliberately high valid memory reserve leaves catalogue jobs queued and reports capacity through progress without consuming an attempt.

## Actual behavior

The resident catalogue reader adds its 768 MiB cap to the effective user reserve in the private supervisor configuration. The older capacity fixture supplied 1,048,576 MiB before that addition. Its combined reservation exceeded the unchanged supervisor limit and correctly raised a configuration error before normal capacity progress.

The native queue candidate `f80922b974256338b07c9d82468bc4c505722976` exposed the mismatch in [the complete-suite shard](https://github.com/TryUniCAD/Kit/actions/runs/47329835850/job/145031039850). Queue eviction cancelled other work; those cancellations are separate from this cause.

## Workaround

Reserve 1,047,808 MiB for this fixture and assert that the generated private supervisor configuration totals exactly 1,048,576 MiB. Retain the progress, queued-state, waiting-evidence and zero-attempt assertions. The separate installed-reader process check still rejects an overflowing combined reservation. Do not raise the supervisor limit or remove either acceptance contract.
