# Accepted policy outputs and checkout provenance

Expected: a checkout pinned to the repository's accepted default-branch commit
is distinguished from a proposed PR checkout. Actual: the CodeQL checkout query
also uses output-name heuristics, treating fields containing `sha`, `commit`,
`head`, `branch` or `ref` as potential PR references. This flagged the accepted
policy checkout even though its value came from the default-branch commit API.

Name the output `accepted_policy`, validate the exact 40-character commit digest,
and retain the accepted repository/default-branch API lookup and immutable
checkout. This changes neither the source revision nor permissions. Keep native
workflow graph verification and all scanner rules enabled. See the
[query implementation](https://github.com/github/codeql/blob/main/actions/ql/lib/codeql/actions/security/UntrustedCheckoutQuery.qll)
and [conditional CodeQL workflow](../../../../Changes/Ci/DecodingPrCodeql.md).
