# Checkpoint and weighted supervisor fixtures depend on current process contracts

## Expectation

A supervisor fixture exercises the same source pinning and admission boundaries as a real workload.

## Actual behavior

Checkpoint publication wrapped the source validator with a callback that only handled individual Git reads. The validator now batches its reads. The legacy native overlay fixture also omitted runtime metadata from its sparse checkout. In the weighted fixture, finite sleeps allowed a peer to finish before a slower stage started, even when each stage reached two concurrent workers.

## Repair

Use the shared batch source validator and include the tracked metadata in the fixture checkout. Hold weighted fixture peers at a bounded rendezvous until two from each stage arrive, then check the recorded start and finish events for overlapping lifetimes and distinct decoder processes.

[Merge queue evidence](https://github.com/TryUniCAD/Kit/actions/runs/53314106074)
