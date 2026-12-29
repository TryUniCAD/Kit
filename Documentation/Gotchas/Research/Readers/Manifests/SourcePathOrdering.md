# Sort source manifests by portable path text

Sorting native path objects can produce different orders on Windows and Linux.
Windows paths compare without case, while Linux paths retain case.
A byte-identical source copy can therefore fail a manifest digest check.

Sort by the relative POSIX path string before hashing each ordered manifest.
The property replay harness uses this ordering on both the host and the isolated worker.
It verifies every copied source digest before decoding controls.
[Research verifier](../../../../../re/solidworks/PropertyResearch/CheckEmptyManagerReplay.py)
