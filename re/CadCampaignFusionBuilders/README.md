# Fusion campaign capture bindings

CAD acceptance is unverified. No native CAD application was run by this worker.

## Ownership

`Register.json` claims `CadCampaignFusionBuilders`, a bounded implementation child
of `CadCampaign20261204`. The parent owns dispatch, the physical host, global
planning synchronization and production decoding. This child owns only the
Fusion capture bindings, focused authoring integration and local evidence.
The selection is the parent's 343-scope matrix, with eight selected Fusion
Feature descendants. Generic `FilletFeature` remains with its existing owner.

## Bindings

| Recipe | Native type | Mode | Driving controls | Native restriction |
| --- | --- | --- | --- | --- |
| `hole-simple` | `HoleFeature` | discovery | diameter and blind depth | Flat bottom, top face at (10,10,10), downward |
| `chamfer-distance-distance` | `ChamferFeature` | discovery | X and Y legs | One vertical edge at (40,20), no tangent propagation |
| `pattern-linear` | `RectangularPatternFeature` | discovery | integer count 2 or 3 | Diameter 6, height 5, X spacing 15, one direction |
| `pattern-circular` | `CircularPatternFeature` | qualification | integer count 2 through 8 | Diameter 4 through holes at radius 6, full Z revolution |
| `mirror-body` | `MirrorFeature` | holdout | seed width | YZ, two independent bodies, no merge |
| `move-body` | `MoveFeature` | discovery | signed X translation | Editable XYZ definition, design coordinates |
| `scale-body` | `ScaleFeature` | qualification | uniform factor | Root origin, solid body |
| `offset-face` | `OffsetFacesFeature` | discovery | signed distance | Top planar face, positive distance outward |

Modes retain the existing capture system's recipe-level lineage reservations.
They do not establish same-family held-out validation. That stage remains open.
The three-value grid refuses the linear recipe because only two integer counts
fit the written 40 mm seed and 15 mm spacing. `Cases/Discovery.json` explicitly
includes both supported counts. Other requested variants fail before document
creation; none is silently approximated by a different native feature.

## Execution

Run `re/automation/InferenceGrid/RunFeatureCatalogue.py` from the exact committed
checkout with `--fusion-catalogue re/Fusion/PlannerCatalog/Data/Catalog.sqlite`,
`--author-samples`, `--authoring-cases` pointing to one of `Cases/Discovery.json`,
`Cases/Qualification.json` or `Cases/Holdout.json`, matching `--capture-mode`,
`--authoring-grid baseline`, `--workers 4` and a new external `--directory`.
Use `--prepare-only` for offline preparation. The root supplies reviewed
`--native-config`, `--native-kind`, `--native-resource` and `--fusion-lifecycle`
for physical execution. The existing controller owns leases and process restart.

The native bridge also requires every new source path from `SourcePins.json`
in its admitted catalogue roster. Source pins include `FeatureRecipeSpecs.json`.
No external code, expression evaluation or supplied operation program is admitted.
The compiler reconstructs the complete typed request from bounded controls and
compares supplied program bytes to that reconstruction.

The existing two-phase flow measures healthy controls around both processes.
Phase A authors and exports. A fresh phase B opens those exact bytes, measures,
rebuilds, edits every declared control, restores it, exports each edit and reopens
it independently. File roles, hashes, process chronology and report verification
remain required. The root must provide the admitted Windows process reader.

Native readings include the complete timeline, model parameters and dependencies,
feature input definitions, body bounds, per-body volume, total volume, center of
mass, surface area and the persisted authoring API ledger. Independent formulas
predict each supported body's volume and bounds and the combined center of mass.
The chamfer uses measured intercepts to resolve left/right edge orientation and
refuses if neither orientation matches the requested world-space legs.

## Verification

`ProcessSmoke.py --directory ABSOLUTE_UNUSED_PATH` executes the real catalogue CLI.
It prepares nine baseline cases across eight scopes, exercises the supported
qualification and holdout ladders and checks five atomic refusals. It does not
import the Fusion API or create CAD documents. The process report binds actual
exit codes and output hashes. Native preparation additionally requires committed
source pins; the root owns native execution and subsequent decoding.

Native acceptance, full decoding, reconstruction, production conversion, generic
fillet and sheet-metal support are not claimed. A PR must not open until the root
provides actual decoded data and all applicable evidence requirements remain met.
