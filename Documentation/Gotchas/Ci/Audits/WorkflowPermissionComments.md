# Workflow permission explanations must be inline

## Expectation

A comment immediately above a workflow permission documents its purpose for
the repository's security check.

## Actual behavior

Zizmor 1.33.1 still reported `undocumented-permissions` for the README progress
workflow when the explanation preceded `contents: write` on its own line.

## Workaround

Place the explanation on the permission line itself. The README workflow needs
contents write access to publish generated files to its dedicated data branch.
The focused offline audit then reported no findings for the workflow.
