# CodeQL large pull request changed file scope

## Behaviour

The pull request CodeQL workflow now records the complete list of files changed by the merge revision (`git diff --name-only -z --no-renames HEAD^1 HEAD`) and writes it to `CodeqlChangedFiles.bin` beside the SARIF results, then sets `CODEQL_CHANGED_SCOPE=1` so the trusted enforcement step reads that fixed file. The list location is never taken from the environment, which keeps the step free of path injection.

`tools/Security/Codeql/CheckFindings.py` classifies a result whose primary location is outside that list as `out_of_scope`. It is retained in `CodeqlClassification.json`, counted in `CodeqlSummary.md` and never blocks. Every other result keeps the existing blocking or advisory dependency classification.

## Why

CodeQL uses diff-informed analysis on pull requests, but when a pull request changes more than 300 files it logs `Cannot retrieve the full diff because there are too many (300) changed files` and reports the whole repository. A very large pull request such as #121 (run 51370966108) therefore failed `PR CodeQL analysis (csharp)` with 584 findings in unchanged `re/` code that passes on main.

The filter applies to every pull request run rather than only skipped-diff runs. When diff-informed analysis works, its results already lie in changed files, so the filter changes nothing, and applying it always avoids detecting the skip from log text.

## Strictness

- A missing, unreadable or empty changed file list fails the step with no receipt.
- Results without a primary file location stay blocking.
- SARIF is never modified, and no query exclusion or suppression is added.
- Runs without `CODEQL_CHANGED_SCOPE=1` (manual audits, queue scans) classify exactly as before.

## Limitations

The workflow runs enforcement from the trusted default-branch checkout, so the behaviour takes effect only after this change is merged to main. A pull request that edits a file still has all findings in that file blocking, including ones on unchanged lines.

## Verification

`tests/Policy/CodeqlChangedScopeProcessTests.py` runs the real process against synthetic SARIF for out of scope only, mixed, empty list, missing list and no list. Running it with the existing CodeQL policy and dependency process tests passed 18 tests. Path policy, steering, ruff, black, pyright and mypy were run on the changed files.
