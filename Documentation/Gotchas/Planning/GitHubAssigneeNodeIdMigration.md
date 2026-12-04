# GitHub assignee node identifiers can change

## Expectation

A previously returned opaque GitHub user node identifier remains usable without a migration response.

## Actual behavior

Assigning the campaign's project draft item succeeded but returned a deprecation warning for the legacy user identifier.
The GraphQL response supplied a replacement in `extensions.warnings[].data.next_global_id`.
This warning did not indicate a failed assignment.

## Workaround and evidence

Use the replacement opaque identifier in subsequent operations.
Read back the project item's assignees to verify the result.
Do not derive identifiers from numeric user identifiers or their apparent encoding.

The campaign's assignment response reported the expected responsible account after the mutation.
See the [campaign change entry](../../Changes/Research/Automation/SolidWorksSerialTen.md).
