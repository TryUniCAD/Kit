# Parameter role consumer audit

The proposed unknown enum is not needed for this corpus. Matching native setters prove internal driving state zero; all saved D1/D5/D6 dimensions carry that state. This audit records why an unresolved role must never be passed through a generic default, but requests no existing role-consumer change.

## Native and neutral domains

`Dimension_c::getDriveState` and the exported `sgDim` getter share RVA `0x146230`, reading a 16-bit `f68`. Named `setDriving` writes zero; `setDriven` writes one. The public API instead documents unknown=0, driven=1 and driving=2. Numeric equality across these domains is not a valid translation rule.

The 40-file source report has 120 control records with internal zero. The independent native record has 80 D1/D5 driving-state-2 observations and no D6 state observation. The profile's `length_mm` also has 40 native driving-state-2 observations; the sealed profile proof requires its internal state zero. D6's driving role follows the same concrete class and exact setter semantics. Its participation in single-wall modes and independent edit qualification remain separate unverified claims.

## Existing consumers

| Path                                                   | Observed behavior                                                            | Relevance to new thin projection                                                                         |
| ------------------------------------------------------ | ---------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| `Core/Adapter.py::Parameters`                          | every non-display native role projects as driving                            | do not pass an unresolved native role through this fallback; construct explicitly source-proven controls |
| `Core/Adapter.py::SketchB`                             | non-display or missing role can become a driving relation                    | build exactly the three proven thin constraints directly                                                 |
| `interchange/Features/DistanceParam.py`                | verifies owned finite units, not role                                        | dedicated thin validator additionally requires the proven role and bounded signs                         |
| `interchange/Features/BoundScaleValues.py`             | verifies owned numeric factors, not role                                     | no new unknown enum is introduced, so no change required                                                 |
| `interchange/Features/Fillets/GetFilletVals.py`        | verifies owned numeric controls, not role                                    | no new unknown enum is introduced, so no change required                                                 |
| `interchange/Features/Axes/ReadAxisExtents.py`         | explicitly requires driving roles                                            | no change                                                                                                |
| `Archive/Construction/Part/Neutral/CheckPlainLinks.py` | native writer explicitly requires driving D1 and exact ordinary scope        | dedicated thin definition/open profile remains outside native writer support                             |
| `freecad/Adapter.py::IsExtrusion`                      | explicitly requires ordinary extrusion definition type                       | a direct `FeatureDef` subclass cannot become a plain pad                                                 |
| `freecad/EditRev/RevAngles.py`                         | requires reference role and source-specific role evidence                    | no change                                                                                                |
| `freecad/EditBodyRev/BodyRevParams.py`                 | requires reference role and source-specific role evidence                    | no change                                                                                                |
| `freecad/EditPlaneRev/PlaneRevParams.py`               | requires reference role and source-specific role evidence                    | no change                                                                                                |
| `Fusion/Sketches/DimParamRoles.py`                     | promotes only reference parameters with an actual qualified driving relation | does not apply to a SOLIDWORKS thin projection                                                           |
| `Fusion/FormulaDeps/FormulaGraph.py`                   | accepts driving user parameters only                                         | no change                                                                                                |
| `freecad/FormulaSheet/SheetScope.py`                   | requires exact serialized driving role                                       | no change                                                                                                |

Paths are under `src/convert/adapters/solidworks/`, `src/convert/adapters/` or `src/convert/Formats/` as their prefixes indicate. Interchange paths are under `src/`.

## Refuted proposal

The preliminary plan considered a new unknown parameter role because saved zero was compared directly with public API zero. That premise was false. The setter analysis resolves the internal role, so adding an enum and changing global evaluators would add unrelated behavior. No such change was made.

Retain raw internal role, public native observations, numeric values and cache/activity qualification separately. Native role is a semantic property; it does not imply every retained control is active in every wall mode or has passed an edit test.
