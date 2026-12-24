# Wcmatch star matching security repair

The development lock now selects `wcmatch 13.0.1` and `bracex 3.3`.
The uv override requires `wcmatch>=13.0.0,<14` because an ordinary targeted upgrade retained 8.5.2.
Use the checked-in lock when synchronizing scanner dependencies.

[GHSA-53pm-wgxf-c6qf](https://github.com/advisories/GHSA-53pm-wgxf-c6qf)
affects versions through 11.1 and identifies 11.2 as patched.
The [11.2 release](https://github.com/facelessuser/wcmatch/releases/tag/11.2)
repairs multi-star filename matching and requires bracex 3.2 or later.
The [queue scan](https://github.com/TryUniCAD/Kit/actions/runs/44842304309/job/136653444827)
found the advisory in the previous lock.

The first repair selected `wcmatch 11.2` and `bracex 3.2.2`.
[GHSA-5fhc-4v76-7q52](https://osv.dev/GHSA-5fhc-4v76-7q52), published on December 22, 2026,
reports slow matching for patterns with several `**` and is fixed in 13.0.0.
The [queue scan](https://github.com/TryUniCAD/Kit/actions/runs/51642015238/job/159626795381)
rejected 11.2 for it.

Verification of 13.0.1 on Windows with Python 3.11: `uv lock --check` with uv 0.12.5 passed,
and only the two package versions and the override changed in the lock.
`tools.Security.SemgrepPaths` passed with Semgrep 1.187.0.
OSV-Scanner 2.5.1 with the repository configuration reported no issues.
The full Semgrep repository scan still requires the merge-group candidate.

Verification of 11.2: uv 0.12.5 resolved 204 packages and `uv lock --check` passed.
Only the two package versions and the override changed in the lock.
No local tests ran.
Semgrep compatibility and security acceptance require the next merge-group candidate; the override alone does not establish them.
No scanner finding was suppressed and all existing gates remain enabled.

The Semgrep queue job first runs `uv run python -m tools.Security.SemgrepPaths`.
This process smoke check gives the installed scanner four real Python inputs and a local rule.
It requires the include glob to select the intended directory and filename, the exclude glob to remove a matching control, and exactly the retained file to produce a finding.
Separate scans exercise the default CLI target filters and the Python rule-level filters that call wcmatch, using the supported `--legacy` launcher switch for the latter.
The ordinary repository scan remains a separate required step in the same allowlisted job.
The smoke check resolves the installed `semgrep` console command from the uv environment; the package module entry point is deprecated and exits before scanning.
