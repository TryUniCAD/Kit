# Legacy model header directory boundaries

Applying the current header layout to a generation-14000 part consumes the beginning of the first string array as an integer, leading to an unresolved reference at byte 22. Omitting that integer alone leaves six files misaligned at the owner name.

In the observed legacy headers the string array follows the root directly. Where the external directory is null a four-byte word precedes the owner. Where it has one entry the owner follows directly. The observed layout does not establish semantic ownership of that word. Require the exact typed owner, tail framing and a matching configuration name. Do not copy the modern map or assume that configuration zero exists. See the [replay](../../../../../re/automation/LegacyGraph/PrefixEvidence.json).
