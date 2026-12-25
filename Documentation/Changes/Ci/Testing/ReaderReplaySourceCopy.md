# Keep bytecode out of reader replay

The [CLI replay case](../../../../tests/CliResearch/ReaderPassTests.py) copies the candidate SDK into a private directory before applying the generated patch.
It now excludes `__pycache__` directories, matching the [candidate reader](../../../../re/automation/InferenceGrid/CandidateReader.py).
The case checks the staged tree for caches before applying the patch. Copy errors for source files still fail the test.

[Shard 8 on 49e5150c](https://github.com/TryUniCAD/Kit/actions/runs/51803231607/job/160151577374) failed while copying [temporary bytecode](../../../Gotchas/Ci/Testing/ConcurrentBytecodeCopy.md).
Black and Python steering passed for the changed fixture. The existing queue case must still apply the patch, run the CLI and check the decoded parameter, value and source span.
This change affects only test preparation. It changes no reader behavior.
