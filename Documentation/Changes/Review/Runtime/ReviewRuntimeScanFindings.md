# Clear review-runtime security findings from the merge queue

PRs #399 to #408 added the account review runtime without a merge-group run.
Their findings stayed on `main`, so every later merge-queue candidate failed Bandit, Trivy and CodeQL JavaScript analysis.
This change repairs each finding in the runtime itself; no scanner, rule, ignore file or suppression changes.

| Scanner | Finding on `main`                                                     | Repair                                                                                                                                                                |
| ------- | --------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Bandit  | `B108` hardcoded temporary directory at `RunModel.py` lines 40 and 53 | The read-only model container now gets a private `noexec` tmpfs at `/run/kit-review`, used for `HOME`, `TMPDIR` and the working directory, instead of a shared `/tmp` |
| Trivy   | `DS-0002` (HIGH) no non-root `USER` in the review `Dockerfile`        | The image ends with `USER node`; the workflow still overrides it with the runner's own UID and GID                                                                    |
| Trivy   | `DS-0026` (LOW) no `HEALTHCHECK`                                      | The image declares a `codex --version` health check, which proves the pinned client still starts                                                                      |
| CodeQL  | Two `js/path-injection` results in `WriteTrust.cjs` lines 7 and 8     | The integrated exporter writes only `ca-certificates.crt` in the fixed build working directory and rejects any output argument, so no path comes from `argv`          |

The certificate bundle, its environment variables, the model pin, the container isolation flags and every CI gate are unchanged.
The integrated runtime TLS smoke verifies the fixed exporter output and rejects an arbitrary output argument before writing a file.

The production docker flags now live in `Runtime/DockerFlags.py`, shared by the current `ModelArguments` runner and a new container smoke, `tests/Policy/Review/RuntimeSmokeTests.py`.
The smoke runs in the complete suite on the Linux shards.
It builds the real image and checks that it declares `USER node` and the health check.
It then runs the image with the exact production flags under the runner's UID.
Inside the container it proves that `HOME` and `TMPDIR` are writable, `/tmp` is not, and the CA variables match.
It also proves that the exported bundle alone verifies TLS to the account service, that the pinned client starts, and that `/auth` and `/output` are writable.
It needs a Docker daemon.

## Verification

- Bandit with the merge-queue command reported `B108` twice on `main` and exits 0 on this change.
- Trivy 0.74.0 (checksum verified) with the merge-queue flags reported `DS-0002` and `DS-0026` on `main` and reports zero misconfigurations, vulnerabilities and secrets on this change.
- CodeQL CLI 2.27.6 with the repository configuration and both query suites (222 JavaScript rules) reproduced the two `js/path-injection` results on `main` and reports zero on this change.
- `tests/Policy/RuntimeTrustTests.py` passes; the exporter emits 118 authorities.
- The in-container TLS probe succeeded locally with the exported bundle and failed with an empty bundle and with a single-authority bundle.
- The container smoke needs Docker, which the authoring sandbox lacks, so it runs in merge-queue audit runs on the PR head.
  The first audit on `7cf7f88` caught a root-owned `/review` tmpfs, now superseded by `mode=0700` with the runner's explicit UID and GID (see [tmpfs mount mode](../../../Gotchas/Review/Runtime/TmpfsMountMode.md)).
  Each audit result below is bound to the revision it names; later heads need their own audit.
- [Audit run 46205055765](https://github.com/TryUniCAD/Kit/actions/runs/46205055765) on `89657f8` collected `tests/Policy/Review/ContainerTests.py::CheckContainer` through the standard planner, and the test passed in Linux shard 6 in 23 seconds.
  The same run passed Bandit, Trivy and `Analyze javascript-typescript`.
  Its other failures are `main`'s aggregation-fixture and Python CodeQL findings, which PR #412 repairs.

A hosted review on the rebuilt image still has to run after merge to confirm account execution end to end.

See [container temporary paths](../../../Gotchas/Review/Runtime/ContainerTempPathScan.md),
[runtime user scanning](../../../Gotchas/Review/Runtime/RuntimeUserScan.md)
and [CodeQL local sources](../../../Gotchas/Ci/CodeqlLocalSources.md).

## Current runtime integration

Task `ReviewRuntimeScannerIntegration`, owner jdharcourt through this Codex session, delivery PR #411. Integrates main `78a22a3df6eafb54b6b2eba36e462bbec9e8f27c` and preserves its validated model and service-tier arguments, named container, timeout cleanup, fixed trust exporter and non-root image health check. The shared production/container-smoke builder retains the same `/run/kit-review` tmpfs, mode 0700 and runner ownership. Both trust-export process cases passed in 0.24 seconds on Python 3.14.7 and pinned Node 22.22.0. Docker is unavailable in this host; the actual container smoke, security scans and heavy acceptance remain assigned to the existing merge-group suite. Current-head CI and review remain pending; historical scanner receipts above are not new-head acceptance.

## Complete-source integration on 2026-11-30

Merged accepted main `54e4a19ce6539ca69fcaeb2e7507bb3770f5c32e` into the original PR #411 history. The conflict resolution keeps the shared isolation builder and retains the complete-source runtime model and bundle-hash validation, pinned direct MCP catalog, read-only `/sources` and writable `/coverage` mounts. Both existing container smoke suites remain in the complete merge-queue suite.

At code revision `9a12a61abcd43844fdba92f48ae044bb7d589c9c`, the real shared-flag container smoke and trust-export process checks passed (3 cases, 1.15 seconds), and the immutable bundle and real Codex direct MCP container regression passed (23.92 seconds). Scoped Black, Python steering and Pyright passed. Colima was restarted; its shared checkout was used for temporary bind mounts because macOS private temporary storage is outside that VM share. Current-head remote CI, configured review and native merge-queue acceptance remain pending. These process probes do not claim authenticated model execution or native CAD acceptance. Native project synchronization remains unavailable because the token lacks `read:project`.

The complete-suite reviewer found that the original smoke basename collided with `tests/Policy/ReviewSecurity/ContainerTests.py` under default pytest import mode. The current smoke is `RuntimeSmokeTests.py`; its production Docker assertions are unchanged. Full remote collection and native queue acceptance remain required.

The container smoke now skips collection execution outside Linux, matching the existing review-security container suite. This prevents Windows from invoking Linux Docker flags or unavailable `os.getuid()` and `os.getgid()` calls. Linux retains every production-container assertion. Static formatting and Python steering are checked locally; cross-platform collection and Linux container execution remain assigned to the native merge-queue suite.
