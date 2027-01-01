# Read display precision and unit systems from SOLIDWORKS parts

After `convert.open_document("Part.SLDPRT")`, inspect the returned
`CadDocument.metadata`. The neutral JSON representation keeps the same fields.
Use membership checks for optional values because zero is a valid precision.

| Key | Meaning |
| --- | --- |
| `source_display_units` | The existing primary length display code expressed as `mm` or `in` |
| `source_display_units_stream` | The existing source path `docProps/ISolidWorksInformation.xml` |
| `source_display_decimal_places` | A single digit from 0 through 9 when the primary format explicitly selects decimal display |
| `source_display_unit_system` | `MMGS` or `IPS` when the saved length, system and mass codes agree |

For example, the inch version of the P02 circle displays a rounded diameter
of 0.39 inches. Its metadata reports `in`, `IPS` and two decimal places. Its
driving diameter remains 10 mm. Do not multiply that diameter by 25.4.

## Evidence and bounds

The [source comparison](../../../../../re/solidworks/WriterResearch/ContentManager.md#sealed-replay)
joins the XML properties to the reopened unit codes and the separate
internal configuration representation. In the order `SW_UnitsLinear`,
`SW_UnitSystem`, `SW_UnitsMassPropMass`, the recognized XML values are
`(0, 5, 2)` and `(3, 3, 4)`. The system names follow the
[SOLIDWORKS system enumeration](https://help.solidworks.com/2024/english/api/swconst/SolidWorks.Interop.swconst~SolidWorks.Interop.swconst.swUnitSystem_e.html).
The [native preference research](../../../Research/Writers/SolidWorks/Metadata/SolidWorksPartInformation.md#native-unit-and-mass-fields)
identifies the independent owners. The [P02 observations](../../../../../re/automation/PairedCaptures/P02/solidworks-4a9e35f34a39/measurements.json)
provide a separate native comparison for the five circle inputs.

Only unique, typed integer properties in the expected user section and
the [corresponding native slots](../../../../../src/convert/adapters/solidworks/Core/Writing/SavedPart/Metadata/InfoSchema.py)
contribute to the published metadata. The existing scalar reader retains
its [separate inch context](../../../../Gotchas/Conversion/Solidworks/DisplayOwnershipAndInchScalars.md)
when the section identity cannot be verified.
A missing or inconsistent mass or system property leaves the system absent.
Missing, ambiguous or nondecimal formatting leaves precision absent.
The one-digit bound describes the reader's existing syntax. Vendor support
for every setting has not been measured. An unknown primary length prevents
the entire projection.

The [integration coverage](../../../../../tests/Convert/Solidworks/Core/CircleOnly)
uses public reads and JSON round trips. Candidate execution is pending.
This change leaves fractional, dual, angular and custom systems, tolerances,
assemblies and writing display preferences outside the claimed scope.
