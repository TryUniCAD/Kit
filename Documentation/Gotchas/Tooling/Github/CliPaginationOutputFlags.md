# GitHub CLI slurp and jq output flags conflict

## Expectation

A paginated API query might combine `--slurp` with `--jq` to filter the combined response.

## Observed behavior

GitHub CLI 2.106.0 rejected that combination during PR 475 review inventory on 4 December 2026: `the --slurp option is not supported with --jq or --template`. The command did not query reviews or comments. An empty result from the rejected command is not evidence that no review exists.

## Workaround

Use `--paginate --jq` to filter each page, with a filter starting at that page's response shape. For a combined JSON document, use `--paginate --slurp` and parse its returned text separately. Keep every page in the inventory and inspect the exit status before interpreting the result.
