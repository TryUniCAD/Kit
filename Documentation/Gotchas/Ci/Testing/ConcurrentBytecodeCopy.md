# Python imports can race a source copy

The research checkout is pinned to one commit, but concurrent Python processes can still write bytecode beneath `src`.
On [shard 8 of 49e5150c](https://github.com/TryUniCAD/Kit/actions/runs/51803231607/job/160151577374), `CheckReplay` encountered `InflateStream.cpython-314.pyc.140383727489552` under `__pycache__`.
The temporary file disappeared between directory enumeration and the copy. The test stopped before it could apply the reader patch.

Use [the recursive ignore argument](https://docs.python.org/3.14/library/shutil.html#shutil.copytree) to omit `__pycache__` when copying a source tree for [reader replay](../../../Changes/Ci/Testing/ReaderReplaySourceCopy.md).
Leave missing source errors visible and check the destination before starting the subprocess, which can create new caches of its own.
