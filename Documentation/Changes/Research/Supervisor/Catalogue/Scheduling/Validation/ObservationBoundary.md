# Check the observation file size boundary

The observation assembler checks the size of every standalone input before hashing and again when it checks file identity before publication. This carries the explicit input limit into [manifest collection](LargeObservationManifest.md). A roster itself still has its own 16 MiB limit.

From `re/automation/InferenceGrid/Authoring/Independent`, run the following command using Windows Python 3.14 or newer. Use a temporary directory outside the checkout on a local fixed drive that supports hard links. Allow at least 257 MiB of free space.

```powershell
python -IB CheckObservationBoundary.py
```

The assembler retains read handles for the manifest and every input through publication. Windows refuses ordinary conflicting opens for writing or deletion. Close writers first and provide enough handles for the entire roster. Each hash reads at most the initial file length. Keep the directories and files under exclusive custody through handoff. Handle retention does not prevent every kind of change, such as a write through a pre-existing memory mapping.

Exit 2 indicates a refusal. A cleanup warning on standard error leaves the publication result unchanged. Inspect the destination and resolve any leftover temporary link before relying on the output. The assembler never replaces an existing destination.

The exercise creates one synthetic file, computes the expected digest independently and runs the adjacent assembler in four fresh processes. It removes its temporary files on exit. A failed assertion produces a nonzero exit.

On Windows with Python 3.14, both routes published the expected digest at 268,435,456 bytes. At 268,435,457 bytes both returned exit 2 with the size diagnostic and left no output. A separate process exercise verified a 618-entry roster, duplicate rejection, stale inputs and preservation of an occupied destination.

These checks cover file collection. They do not establish training history, eligibility, owner approval or native acceptance.

Private Windows exercises also published 2,048 inputs, released all 2,049 read handles and blocked attempts to append or overwrite during collection. Twenty overlapping publishers targeting a single destination produced one exact result, 19 refusals and no staging residue. Injecting a false close result after a real close emitted a warning on both successful publication and digest refusal.
