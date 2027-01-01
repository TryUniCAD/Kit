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
uses public reads and JSON round trips. See the accepted delivery below.
This change leaves fractional, dual, angular and custom systems, tolerances,
assemblies and writing display preferences outside the claimed scope.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/981#pullrequestreview-6585150966) covered excerpts at `fb658118a086ab555c4038ea94e75940175ce8c6`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53177863663) passed at `10c704f22cd769cdf5bc894b8c015c2c61d0ef27`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/10c704f22cd769cdf5bc894b8c015c2c61d0ef27) is `10c704f22cd769cdf5bc894b8c015c2c61d0ef27`.

Offline display preferences only. All 53 selected Linux cases passed, covering display units and precision, circle reads, process conversion and refusal of conflicting precision. No new native or feature qualification.

Linux call records for this scope (53 passed) · [TestReport-1](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417066528) · [TestReport-2](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416883825) · [TestReport-3](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416762798) · [TestReport-4](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417450981) · [TestReport-7](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417041962) · [TestReport-8](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417031329) · [TestReport-9](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416618220) · [TestReport-10](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417196555) · [TestReport-11](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417191141) · [TestReport-12](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417725767) · [TestReport-13](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416452904) · [TestReport-14](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18415459962) · [TestReport-15](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416849020) · [TestReport-16](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417372030) · [TestReport-18](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416543408) · [TestReport-19](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417620451) · [TestReport-20](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417700770) · [TestReport-22](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416583388) · [TestReport-23](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417680411) · [TestReport-24](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18415879173) · [TestReport-25](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417003545) · [TestReport-28](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416966538) · [TestReport-29](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417121853) · [TestReport-30](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417695380) · [TestReport-31](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416452926) · [TestReport-32](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18415744449) · [TestReport-34](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417850471) · [TestReport-35](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416004705) · [TestReport-36](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417535916) · [TestReport-38](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417620400) · [TestReport-39](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18416849333) · [TestReport-40](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417113017) · [TestReport-42](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417073034) · [TestReport-43](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417372010) · [TestReport-44](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417441926) · [TestReport-45](https://github.com/TryUniCAD/Kit/actions/runs/53177863663/artifacts/18417531509)
