# A tracking class can persist only inherited fields

An uninitialized reflected member set does not establish an empty class. In four recorded Fusion body-attribute controls, the version-zero `TrackedNsEntity` record retains 22 opaque bytes when its whole inheritance chain is unknown.

The exact-build PC metadata initialization attaches the `TrackedElement` base without registering own members. Its base separately registers the two strong-reference fields `m_rRecipe` and `m_rTargetOccurrence`. Both references consume the complete record in all four controls and resolve the body/occurrence graph. The original opacity was a missing class declaration, not an additional 22-byte own field.

Require the exact class identity, version, base and namespace, reconstruct the entire typed segment, and check reciprocal native ownership. Keep the public semantic-class refusal until the feature translator validates the additional meaning. Do not equate an empty reflected member list with an empty serialized record or silently allow opaque graph nodes.

[The static facts](../../../../../re/CadCampaign20261205/TrackingGrammar/StaticSchemaFacts.json) and [four-schema replay](../../../../../re/CadCampaign20261205/TrackingGrammar/FourSchemaReplay.json) retain the evidence. No vendor library or code listing is included.
