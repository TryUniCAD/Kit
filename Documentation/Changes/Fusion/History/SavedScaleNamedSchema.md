# Publish the exact saved scale schema for named graph reads

The named Fusion graph now recognizes the measured version-3 `DcScaleFeature` class through an explicit saved-only schema declaration.
The declaration equals the pre-existing native catalog schema.
The catalog already decoded these nine own fields. This change adds zero newly typed bytes.

The named graph requires the exact metadata version, base GUID and class space.
Scale and inherited groups must contain typed fields without opaque data.
Other class policies remain unchanged.
Unknown version `4` stays opaque in partial container inspection and is refused by the named graph.
`AuthorSchemas`, semantic class checks and native writers are unchanged.

## Evidence

Eight genuine archives reconstruct every scale payload and all 24 metadata and bulk segments byte for byte.
The comparison covers 72 own field values, including uniform and nonuniform factor layouts.
The [frozen candidate proof](../../../../re/CadCampaign20261204/FusionScaleSemantics/Evidence/SchemaCandidateProof.json) explicitly selects the candidate schema instance.
It also retains the original typed state. No opaque-byte reduction is claimed.

A read-only native probe reopened the exact campaign baseline between healthy pinned controls.
Saved schema XML confirms the nine member names, lexical order, class GUID, base and version.
Public reflection records all nine members with option mask `51`.
`PEntity.Properties 304` independently confirms their saved values and reference targets.
The [native readback](../../../../re/CadCampaign20261204/FusionScaleSemantics/SchemaNativeTruth.json) retains the source and XML hashes.
The uploaded archive remained unchanged. All owned documents closed, and Fusion returned idle and healthy.

The maintained archive integration scenarios cover eight valid scales, two unknown-version archives and two records with appended payload data.
The prior body-scale cases also remain in the same complete repository test suite.
[Process evidence](../../../../re/CadCampaign20261204/FusionScaleSemantics/Evidence/NamedSchemaProcessChecks.json) records the exact sources and results.

## Current limit

Both strict public CLI probes now reach `Native Fusion projection requires a sketch followed by one extrusion`.
They create no output and request no partial fallback.
This named schema prerequisite does not qualify the complete scale feature, native document, writer or conversion.
Nonempty sketch-tracking references and unseen class versions need separate evidence.
The boolean `scaled` is preserved as exposed. Its false-state transition was not measured in this bounded corpus.

See the [semantic evidence](../../../../re/CadCampaign20261204/FusionScaleSemantics/README.md#exact-named-scale-schema-prerequisite), [reader guide](../../../Reference/Research/FusionResearchReader.md#saved-scale-semantic-evidence) and [typed-versus-named gotcha](../../../Gotchas/Conversion/Fusion/History/TypedScaleMayLackGraphName.md).
