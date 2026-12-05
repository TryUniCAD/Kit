# CodeQL1.9.1 misclassifies casts between unresolved vendor types

Expected: a no-build C# database distinguishes required COM interface conversions from casts to the same resolved type.

Actual: [PR499 SARIF](https://github.com/TryUniCAD/Kit/actions/runs/47538606687/artifacts/15939649611) identifies both operands as unknown and emits seven `cs/useless-cast-to-self` findings with C# query pack1.9.1. The required licensed interop assemblies are intentionally absent from the source checkout. Removing those casts would change actual compilation or COM behavior.

Use the upstream query repair documented in [CodeQL2.26.4](https://codeql.github.com/docs/codeql-overview/codeql-changelog/codeql-cli-2.26.4/), pinned through the accepted query configuration. Retain both complete security-and-quality and experimental suites, native alert publication and findings enforcement. Do not copy proprietary assemblies into the repository or suppress the query. Verify the repaired PR scan after trusted rollout.
