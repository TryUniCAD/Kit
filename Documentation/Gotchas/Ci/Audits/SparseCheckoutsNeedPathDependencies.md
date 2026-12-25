# Sparse checkouts need local path dependencies

Expected: a CI job that scans only `src` and `Cli` can check out only those folders.

Actual: `uv sync` installs the default `dev` dependency group, which includes
`policy-sentry` from `modules/PolicySentry`. A sparse checkout without that folder
stops with `Distribution not found` before the scan starts.

Workaround: list `modules/PolicySentry` in every sparse checkout whose job syncs the
default dependency groups. Jobs that pass `--no-default-groups` do not need it.

Evidence: [failed Zizmor job](https://github.com/TryUniCAD/Kit/actions/runs/51637526009/job/159611797013).
