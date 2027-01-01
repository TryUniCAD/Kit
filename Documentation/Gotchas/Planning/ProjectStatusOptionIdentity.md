# Preserve project status option identities

## Expectation

Adding project categories preserves existing card assignments automatically.

## Actual behavior

The GitHub field update replaces the supplied option list.
An existing option without its original ID can lose its identity and clear item field values.
The former importer also collapsed active, checking and open states into In Progress.
Its preservation rule then retained historical activity indefinitely.

## Workaround

Read the complete live option list before extending it.
Include each existing option ID in the replacement request.
Rename the unstarted inventory option to Planned without replacing its ID.
Add the separate queued-work Todo option and retain Done identities.
Use the shared category rules and preserve newer manual categories.
Keep historical unconfirmed activity in Needs Triage until an owner supplies fresh evidence.

The [GitHub Projects GraphQL contract](https://docs.github.com/en/graphql/reference/projects#projectv2singleselectfieldoptioninput)
documents option identity preservation.
The [decoder category guide](../../Planning/DecoderStatuses.md) describes migration and retry behavior.
