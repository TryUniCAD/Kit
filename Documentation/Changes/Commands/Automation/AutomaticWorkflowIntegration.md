# Automatic workflow integration

PR #457 integrates main `092fd3152f41aeaf806a19f6470edc0dbfcee6b2` into delivery head `b5a4b61faacd7bcb74ebdda9ee95a31315c1bd9f`.
The only textual conflicts were the generated planning board data in JavaScript and JSON.
The planning builder regenerates these files from both branches' source records.
The CLI, native-host transport, recovery logic and their existing process coverage merged without source conflicts.

Task `CliAutomaticWorkflow` retains its checking status and original delivery ownership.
The planning links now identify the upstream delivery branch and PR #457.
The dated forge snapshot preserves superseded deliveries and records their observed states separately from acceptance.
Native project synchronization remains unavailable through the connected tools.

## Use and verification

Use the [automatic workflow commands](AutomaticWorkflow.md) and [native host setup](AutomaticNativeHosts.md) from the same committed revision on client and host.
The integration regenerated all 19 planning views with Python 3.14.6 in UTF-8 mode.
The immediate `--check` run matched every recorded source.
Prettier 3.6.2 accepted both edited Markdown pages and the two planning source JSON files without changes.
The working-tree whitespace check passed.
The staged conflict inventory is empty, the staged whitespace check passed, and full-tree path policy passed for 22,157 tracked paths.
Fresh remote CI and configured current-head review remain required after publication.

Live SOLIDWORKS and Fusion acceptance remains deferred to licensed PR test machines.
No application measurement, editable conversion qualification or merge-group acceptance is established by this conflict repair.
