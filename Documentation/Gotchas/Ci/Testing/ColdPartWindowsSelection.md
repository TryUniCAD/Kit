# Measured part tests need the Windows cold part selection

Adding a module to the SOLIDWORKS test directory puts it in the complete collection. That alone does not select it for the Windows platform job.

The [Windows selection](../../../../.github/workflows/MergeQueue.yml) includes the `tests/Convert/Solidworks/PlainWriting/Cold` prefix and one separate measured CLI test. A module named `PartEditTests.py` misses that prefix. An incompatible compression runtime can then exercise only refusal of the archived control. The edited receipt also requires its exact Windows self locator.

Use the existing prefix for [cold part edit cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdPartEditTests.py). The Windows process check claims a new temporary directory at the measured location, compares the CLI output with the measured stream and removes the owned output. Inspect platform selection and outcomes separately from Linux collection.
