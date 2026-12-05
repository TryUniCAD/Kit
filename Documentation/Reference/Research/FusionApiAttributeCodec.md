# Typed Fusion API attribute records

The document reader decodes seven exact class declarations in `EntityTracking`. The vocabulary is in `src/convert/Formats/Fusion/DocumentCodec/Vocabulary/ApiAttributeClasses.json`. Only the reader and native graph name catalog load it. `AuthorSchemas` does not load it, so this addition does not add class rows to Kit-authored documents.

| Class                   | Version | Own fields                          |
| ----------------------- | ------- | ----------------------------------- |
| APIAttributeAssetRoot   | 0       | none                                |
| APIAttributes           | 0       | owners, parent                      |
| APIAttributeOwner       | 0       | attributes, parent                  |
| APIAssetAttributeOwner  | 0       | owningRootEntityName                |
| APIEntityAttributeOwner | 0       | owningObjectPath, owningObjectType  |
| APIAttribute            | 1       | group, isCopied, name, owner, value |
| APIAttributeLookupTable | 0       | attributes                          |

The two owner classes inherit the `APIAttributeOwner` fields. Class GUIDs, base GUIDs and versions remain exact. Other versions keep the existing unsupported-record behavior.

Attribute group and name fields use the existing UTF-16 wire type. The value uses a new UTF-8 wire type with a four-byte little-endian byte count. The reader and emitter keep exact Unicode, including empty values and control characters. They reject invalid encodings, truncated input and values over the existing 65,536-byte text limit. This wire behavior does not prove that the Fusion API accepts every control character.

Lookup entries use counted sequences of pairs. The inner sequence can contain the same attribute name on different owners. The codec preserves these entries and their order. It does not merge them into a dictionary or reject legal repeated names as duplicate map keys.

## Evidence and limits

The research corpus contains fourteen controlled native files, including two reserved holdouts. It covers empty, changed, Unicode and deleted values, multiple names, document ownership, component ownership, body ownership and feature ownership. Native saved and reopened values match the research field model. The registered schema dump supplies own member names and inheritance. It does not supply every serializer option or legal semantic domain.

The production codec validation also reads ten real campaign feature files. All API attribute groups become typed. Tracking records reached from body ownership remain opaque and unsupported. The strict semantic class policy remains unchanged. Typed metadata does not establish a complete feature decode, a portable model, writer support or native conversion acceptance.

The observed `isCopied` values are true. Copy behavior with a false value remains unqualified. The general wire parser retains booleans; it does not infer a vendor copy policy. An additional native component contrast verifies two outer lookup groups and three public values. Larger or different lookup domains still need their own qualification. Root-owned attribute graph ownership and neutral feature semantics remain separate qualification work.

The [research corpus](../../../re/CadCampaign20261204/FusionAttributes/TypedCodec/README.md) records source hashes, saved schema facts, native observations, reserved holdouts and unresolved tracking spans. No production module imports the research corpus or reads captured records as defaults.

See the [change entry](../../Changes/Research/Campaigns/FusionTypedApiAttributes.md) for the actual verification receipt. See [preserved stream slack](../../Gotchas/Conversion/Fusion/Records/FusionIndexedPayloadIncludesStreamSlack.md) before comparing individual record payloads with the indexed final span.

The [native NUL observation](../../Gotchas/Research/Workers/Verification/FusionAttributeNulTruncation.md) records immediate API truncation. Syntactic UTF-8 preservation is not a claim that the API accepts embedded NUL.
