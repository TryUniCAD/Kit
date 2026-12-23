# Code Quality findings use a separate endpoint

The code-scanning alert API does not include managed Code Quality findings.
An empty code-scanning result therefore does not establish an empty Code Quality inventory.

Use `gh api --paginate` with `/repos/OWNER/REPO/code-quality/findings?state=open&per_page=100`.
Supply the `X-GitHub-Api-Version: 2026-03-10` header.
The authenticated inventory returned 958 open findings on 2026-12-03.

See the [GitHub endpoint documentation](https://docs.github.com/en/rest/code-quality/code-quality#list-code-quality-findings-for-a-repository).
