# Intake copies hide reserved names

Expectation: a check of the ranked source path refuses a part from a reserved set.

Actual behavior: the gap intake stores each part under its hash, so the ranked path never
contains the name that the part arrived under. A reserved name appears only in the `files`
map of the intake's `Current.json`.

Workaround: check every name that `Current.json` lists for the hash, and compare the bytes
with the reserved repository parts. `Gate.admit_intake` in `ReaderStopWorker.py` and
`Intake.prove` in `GapRepairLink.py` do this.
