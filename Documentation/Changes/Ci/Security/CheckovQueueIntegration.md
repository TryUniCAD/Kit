# Integrate Checkov after the accepted SBOM repair

PR #451 updates the locked Checkov scanner to 3.4.11.
Its earlier lock entry conflicted with the Checkov 3.4.8 resolution accepted in PR #435.
This integration retains 3.4.11 and its two updated dependencies, bc-detect-secrets 1.5.55 and bc-python-hcl2 0.4.5.
It preserves CycloneDX 9.0.0, semgrep 1.187.0 and the shared runtime manifest command accepted on main.

Pinned uv 0.12.5 validates the complete frozen lock with 205 resolved packages.
The frozen Python 3.11.15 installation reports Checkov 3.4.11.
The shared production SBOM command passes in 3.33 seconds, producing validated CycloneDX 1.6 JSON with its locked runtime component.
Dependabot concurrently refreshed its head to `93fb1903f4e55ec0c35bcafd24954e25ed7d34e6`; its lock bytes exactly match this resolution.
The refreshed head is retained without rewriting published history.
The [SBOM PR process gate](CycloneDxQueueCompatibility.md) remains enabled.
The Checkov scanner, all other security jobs and complete queue acceptance remain required on the candidate.
Fresh integrated-head CI and review remain pending; lock validation alone does not establish a successful security scan.

Task `CheckovQueue20261203` in `Documentation/Planning/Links.json` owns this integration.
It starts from accepted main `9b7e29207209788935cc5cab29f627a40d3f1715` and prior PR head `2efacc616c8c1a92e04d68ff9a269f18117bc064`.
Native project synchronization is pending because the available credential lacks project access.
No additional gotcha was discovered beyond the recorded lock conflict and existing SBOM compatibility issue.
