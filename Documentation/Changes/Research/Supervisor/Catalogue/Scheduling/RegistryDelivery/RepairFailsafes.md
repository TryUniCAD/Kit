# Repair admission and deferral reporting

The registry repair dispatcher holds new repair and coverage attempts when less than 10 GiB is free on the output, repository, worktree, home or temporary volume, or when free space cannot be checked. It also retains the existing 6 GiB physical-memory floor. It logs changes in admission state and checks again immediately before starting an agent. The floor is a reserve, not a guarantee against concurrent disk use. Existing agents continue to run.

The integrator logs a repeated deferral only when its reason changes, per repair and for whole-pass failures. The in-memory record resets after success or process restart. Retrying is unchanged.

Use the existing dispatcher and integrator commands in [registry repair dispatch](RegistryRepairDispatch.md). Verification evidence is recorded in the PR; no live registry, native process or model is used for these checks.

On 26 December 2026, a temporary-folder Windows process smoke check blocked a fake agent for simulated full and unreadable disks, launched it with simulated headroom, and exercised repeated, changed, recovered and recurring integrator pass errors. No live registry or model was used. Ruff passed for both changed scripts and the repository path policy passed in full-tree mode. PR CI and review remain pending.
