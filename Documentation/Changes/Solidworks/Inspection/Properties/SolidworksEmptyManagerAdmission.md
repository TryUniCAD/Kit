# Read empty advanced property owners

The part reader now accepts a fully parsed advanced property manager whose actual file and cut-list scopes are empty.
Previously, its single container row caused an optional text refusal even after the structural empty-owner check passed.

Use the ordinary `open_document` or `kit decode` path.
There is no new configuration option.
The reader still validates each XML scope and its physical configuration owner before publishing literal text.
Existing save and empty-configuration provenance remain available independently of optional text admission.

The supported advanced profile requires one key-zero container with concrete, schema-one file and cut-list children.
Populated lists, unknown owners, unsupported policies and trailing bytes remain refused.
A binary-only empty manager adds no text-specific publication restriction.
The existing native feature and conversion gates still apply.

The affected property and standalone-circle integration and process workflows passed all 65 cases on Python 3.14.
The sealed replay uses the existing isolated pipeline and records incomplete coverage when a reserved capture lacks independent native qualification.
All 23 evaluated archives resolve the property guard and preserve 649 native measurement matches.
These comprise one discovery case and two independently qualified withheld cases.
Six reserved cases still lack qualified captures.
The [research record](../../../../../re/solidworks/PropertyResearch/EmptyManagerAdmission.md) separates existing loader proof, the caught guard, replay evidence and unclaimed CAD acceptance.
The [owner gotcha](../../../../Gotchas/Conversion/Solidworks/Archive/Properties/ManagerRowsAreNotTextValues.md) explains the distinction between containers and values.
The planning outputs reproduce before and after the change with the unchanged trusted main generator.
The [source-ordering gotcha](../../../../Gotchas/Research/Readers/Manifests/SourcePathOrdering.md) and [archive-export gotcha](../../../../Gotchas/Git/ArchiveExportOmitsResearch.md) retain verification pitfalls.

This delivery does not establish full eight-case qualification, hosted CI, configured approval, merge-group acceptance or native CAD output acceptance.
