# Repair reviewer merge-queue acceptance

Native candidate `36b8c9039701137a1d631acd80fd7b56053ebcac` failed [acceptance run 46264727335](https://github.com/TryUniCAD/Kit/actions/runs/46264727335).
The failed source head was `b6f30b6fc762d73730af1ea14b28de94a09d419d`.
Python CodeQL reported 24 findings, one TLS process check failed, and the Gitleaks history fixture could not retrieve its pinned source.

## Repairs

The history fixture explicitly fetches its immutable source commit before reading the historical file.
A full default-branch history checkout does not include an unmerged commit removed by squash delivery.
The expected checksum, exact-path detector classification, negative controls and full history scan remain unchanged.

The certificate exporter writes one fixed filename in its working directory and continues to reject output-path arguments.
The image selects `/etc/ssl/certs` before export and restores `/` afterward.
The process check runs that same exporter in a private directory, verifies TLS and proves argument rejection leaves no output.
No root-only host file write is needed during verification.

Reviewer paths now pass lexical containment before filesystem resolution and canonical containment before file access.
The normalized form is used only for containment; the original path retains symlink and parent traversal semantics during canonical resolution.
Alias candidates derive only from allowed roots and must resolve exactly to those roots.
A known-root alias must resolve to its already permitted directory before it qualifies.
The API method comes from a literal method allowlist before the real `gh` subprocess starts.
The CodeQL models identify the top-level module and its member chain, as required by [Python API graphs](https://codeql.github.com/docs/codeql-language-guides/using-api-graphs-in-python/#module-imports).
Every modeled boundary retains explicit containment or allowlist validation.
No query, threat model, scanner rule or suppression changed.

The app configuration validator also matches the installed Actions-write and Contents-write permissions.
The publisher token remains contents-read.
GitHub recalculated the existing app approval as eligible after the owner accepted the installation update.
This permission correction changes no branch rule or required approval count.

## Actual verification and limits

The [receipt](QueueAcceptanceEvidence.json) records source hashes and process results.
Thirty-five process and repository-policy checks passed locally with pinned Pytest 9.1.1 and Node 22.22.0.
They cover valid and rejected report paths, output traversal and symlinks, hostile runner roots, API option injection and real exporter TLS.
A clean Git probe first lacked the historical commit, then passed the actual Gitleaks fixture with scanner 8.30.1 after fetching it.
Both unrelated-path and altered-checksum controls still returned rejection code 23.
Strict Mypy, steering, explicit Ruff and Pyright passed; Pyright reported three existing unrecognized configuration settings.
Pedantic Zizmor reported no findings in offline mode.
Bandit 1.9.4 passed on the reviewer sources with the unchanged CI rule selection.
Three added process regressions failed against the previous lexical guard and passed after preserving symlink-parent semantics.
Remote audit 46266959022 passed Python CodeQL and Gitleaks on the earlier repair revision.
It found a Bandit warning in the global alias table; the revised guard derives aliases only from allowed roots.
That earlier audit does not establish acceptance of this revised guard.

The shared suite also gains a real Linux container smoke that builds the production image and obtains its exact isolation arguments from `ModelArguments`.
It verifies private writable mounts, a read-only system path, client startup and HTTPS verification with the exported authorities.
It uses empty authentication fixtures and performs no model request.
This smoke runs through the existing queue planner and Linux shards, with remote execution still pending.

The local machine has no running Docker daemon or CodeQL CLI.
A remote audit and current-head review are required before readiness.
Native merge-queue acceptance remains required before merge.
Existing PRs #411 and #412 retain their separate repair histories and branches.
The shared #413 coordination record identifies this session's ownership of the current-base repairs.
