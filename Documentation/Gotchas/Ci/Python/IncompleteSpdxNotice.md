# A lone SPDX line is not an allowed comment block

Expected: a new Python test containing only `SPDX-License-Identifier` has a recognized license notice.
Observed: the rationale and steering checks rejected that lone line as a new explanatory comment.
The repository recognizes the complete standalone SPDX notice with its copyright attribution.

Use the full existing project notice on new test files when adding an SPDX header.
Preserve the attribution and keep both comment gates enabled.
The telemetry PR failure is retained in [the rationale job](https://github.com/TryUniCAD/Kit/actions/runs/47465621306/job/145501544242).
