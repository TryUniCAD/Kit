# Unknown vendor signatures can obscure required fillet interface casts

Expected: static analysis distinguishes an object returned by a vendor API from the interface required by the caller.

Observed: PR #492's build-mode-none analysis reported eleven casts between unknown types as redundant.
The job printed configuration for C# query pack 1.9.2, but its query execution and SARIF identified bundled pack 1.9.1.
The [upstream release note](https://codeql.github.com/docs/codeql-overview/codeql-changelog/codeql-cli-2.26.4/) documents the unknown-type false positive.
The declaration alone therefore did not establish the executed query version.

Retain required COM interface conversions and make the incoming `System.Object` boundary explicit.
Do not delete those casts or suppress the query to satisfy this extraction result.
Keep exact runtime checks and verify the resulting source through fresh analysis and compiler-process coverage.
See [the repair and original artifact](../../../Changes/Research/Catalogue/FilletValidationContracts.md).
