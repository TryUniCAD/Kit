# Edit save names drop a zero decimal part

**Expectation:** a save of the edit `height_mm` = `14.0` is named like the compiled
Python case, `edit-height_mm-14.0`.

**Actual behavior:** `ProgramPhases.cs` formats the number with the .NET `R` format,
so the file is `edit-height_mm-14`. Very small numbers differ as well, for example
`1E-05` and `1e-05`. A comparison by name calls a complete capture partial.

**Workaround:** compare the parameter name and the number, not the text.
`state_of` in `ExperimentQueue.py` does this. A second difference in the same
receipts: `measurements.errors` is an empty list, while `receipt.errors` is `0`.
