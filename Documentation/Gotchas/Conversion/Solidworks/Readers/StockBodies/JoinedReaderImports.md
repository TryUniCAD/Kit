# A generated join proof imports part preparation

Importing the reader used to load the writer before the caller selected any part. The [isolated runtime check](https://github.com/TryUniCAD/Kit/actions/runs/53253491832/job/164916383709) detected `Core.Writing` in the imported modules on candidate `44e4807739d405319e14242a54f47a03b378b606`. All seven joined part cases passed on that candidate.

The proof imports `PrepareJoined`. Its option validation imports the measurement key under `Core.Writing.Measured`. Resolve the proof after recognizing a supported generated join. Ordinary reader discovery and unrelated file types can then avoid initializing the native writer while a recognized join must still regenerate every stream. Preserve the [fresh process check](../../../../../../tests/Convert/Runtime/DeferredImportProgram.py).
