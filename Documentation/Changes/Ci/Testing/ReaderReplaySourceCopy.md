# Keep bytecode out of reader replay

The [CLI replay case](../../../../tests/CliResearch/ReaderPassTests.py) copies the candidate SDK into a private directory before applying the generated patch.
It now excludes `__pycache__` directories, matching the [candidate reader](../../../../re/automation/InferenceGrid/CandidateReader.py).
The case checks the staged tree for caches before applying the patch. Copy errors for source files still fail the test.

[Shard 8 on 49e5150c](https://github.com/TryUniCAD/Kit/actions/runs/51803231607/job/160151577374) failed while copying [temporary bytecode](../../../Gotchas/Ci/Testing/ConcurrentBytecodeCopy.md).
On [shard 8 of e36bf4b8](https://github.com/TryUniCAD/Kit/actions/runs/51805594730/job/160159029574), the replay passed in 16.743 seconds according to [the pytest report](https://github.com/TryUniCAD/Kit/actions/runs/51805594730/artifacts/17855559810).
It applied the patch, ran the CLI and checked the decoded parameter, value and source span.
This change affects only test preparation. It changes no reader behavior.
