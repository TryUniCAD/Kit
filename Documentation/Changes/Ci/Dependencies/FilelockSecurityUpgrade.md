# Filelock security override

The locked development environment now requires `filelock==4.3.0` through the existing uv override.
`safety` is the locked package that consumes this dependency.
Use the existing frozen environment commands; no new install option is required.

PR #468 candidate `04a53d8865b6f1c3e7c2a26a84e6a7d69a9d4764` failed its [OSV audit](https://github.com/TryUniCAD/Kit/actions/runs/47555826555/job/145785744989).
The inherited `filelock==4.2.4` pin matched seven low-severity advisories, all with fixed version 4.3.0:

- [GHSA-jw9g-h6rh-jp8v](https://osv.dev/GHSA-jw9g-h6rh-jp8v)
- [GHSA-q5j8-xrw5-8mhf](https://osv.dev/GHSA-q5j8-xrw5-8mhf)
- [GHSA-qg3h-xpfc-449f](https://osv.dev/GHSA-qg3h-xpfc-449f)
- [GHSA-qhq2-c99f-cqjv](https://osv.dev/GHSA-qhq2-c99f-cqjv)
- [GHSA-v72p-9mx4-gh3c](https://osv.dev/GHSA-v72p-9mx4-gh3c)
- [GHSA-vggp-mrgc-7g8j](https://osv.dev/GHSA-vggp-mrgc-7g8j)
- [GHSA-x3f4-g3q6-f985](https://osv.dev/GHSA-x3f4-g3q6-f985)

The [upstream release](https://github.com/tox-dev/filelock/releases/tag/4.3.0) was published on 2026-11-22 and supports Python 3.11 or later.
The existing seven-day dependency cooldown, supported Python environments, and every security gate remain unchanged.
No advisory was ignored.

uv 0.13.8 regenerated lock revision 5 with only the `filelock` package changed.
The resolved package count remains 205.
CI-pinned uv 0.12.5 passed `uv lock --check`.
Frozen installation dry runs passed for Python 3.14.6 with the `dev` extra and Python 3.11.15 with all groups and extras.
These commands installed nothing and ran no tests.
Current-head CI, configured approval, and a fresh candidate OSV audit remain required.
The [lock generator gotcha](../../../Gotchas/Ci/Dependencies/UvLockGeneratorRevision.md) records why the generator version differs from the CI verifier.
