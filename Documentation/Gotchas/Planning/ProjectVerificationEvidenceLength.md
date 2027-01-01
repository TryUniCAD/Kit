# Keep project verification evidence within the text limit

## Expectation

A project update can append a queue retry and its run link to existing verification evidence.

## Actual behavior

During [B11 first-use verification](https://github.com/TryUniCAD/Kit/pull/951), GitHub rejected a 1,131-character update to `Verification evidence` with `Column value must be a valid value for text column`.
Reading the project item again returned the previous 960-character value.
The error did not identify the cause.

## Workaround

Use the 1,024-character limit that the [project observer](../../../re/automation/Planning/Status/Observe.py) applies to `Decoder evidence` as a guide.
The first-use check did not establish the exact limit for `Verification evidence`.
Retain revision identifiers, outcome, scope limits and links to the full records.
Put detailed history in the owning register.
Read the field back after writing it.
The [first-use item](https://github.com/orgs/TryUniCAD/projects/1?pane=issue&itemId=360501762) accepted the shortened 867-character update with both queue attempts.
