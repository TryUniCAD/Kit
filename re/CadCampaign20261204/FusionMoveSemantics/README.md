# Fusion Move semantic projection

Bounded SDK projection for the campaign's two native `move-body` archives. No native job was launched for this work. The native oracle observations already recorded by the campaign remain the independent source of truth.

## Decoded meaning

| Field                       | Baseline               | Edited                 | Proof                                                    |
| --------------------------- | ---------------------- | ---------------------- | -------------------------------------------------------- |
| Native feature / matrix     | 304 / 312              | 304 / 312              | exact typed versions and local references                |
| X binding / model parameter | 319 / 318, `d6`        | unchanged              | reciprocal owner and parameter links                     |
| X expression / driver       | `dx_mm`, parameter 303 | unchanged              | live expression dependency, not authoring ledger         |
| X current value             | 1 cm = 10 mm           | 1.5 cm = 15 mm         | native API and cached 16-entry transform                 |
| Y / Z parameters            | `d7` / `d8`, `0 mm`    | unchanged              | independent bindings 322 / 325                           |
| Selected body chain         | 305 → 308 → 302 → 296  | unchanged              | exact asset/component/scope + preceding creator 264      |
| Native lifecycle            | in place, design space | unchanged              | original body identity and complete collection inventory |
| Start/end ASM state         | 9 → 10                 | 24 → 25                | current feature values equal closed history slots        |
| Prior / final prism         | unshifted / translated | unshifted / translated | exact ASM incidence, point, line and plane checks        |
| Bounds, mm                  | (10,0,0)–(50,20,10)    | (15,0,0)–(55,20,10)    | native API and independently derived BRep                |
| Volume / area               | 8000 mm³ / 2800 mm²    | unchanged              | actual native measurements                               |

Both archives produce `BoundMove`, three live axis identities, an exact historical source selection and a derived six-face / twelve-edge / eight-vertex body. Full interchange JSON serialization retains original history, parameters, flags, source archive bytes and typed nested generic-name metadata.

## Verification

- [SemanticReport.json](Evidence/SemanticReport.json): 96 exact native-value comparisons across reopened, rebuilt and edited observations
- [NativeTruth.json](Evidence/NativeTruth.json): source-bound native observations and application/control evidence, without authored command ledger
- [SourcePins.json](Evidence/SourcePins.json): exact loaded production source hashes
- [ProcessChecks.json](Evidence/ProcessChecks.json): real archive integration and existing Scale compatibility, formatting, typing and steering results
- [CliChecks.json](Evidence/CliChecks.json): four actual CLI subprocesses; partial decode returns live `BoundMove`, strict decode refuses the unchanged projection gate
- `MoveBodyBaseline.Document.json` and `MoveBodyEditDxMm.Document.json`: complete decoded SDK documents

Run `PYTHONPATH=src:. .venv/bin/python re/CadCampaign20261204/FusionMoveSemantics/RunChecks.py`. The test module is discovered by the repository's existing complete pytest/merge-queue execution path. It adds no separate test runner or workflow.

Reproduce source-bound native comparison with `VerifyMove.py --native-report /path/to/Capture-phase-b-report.json --output NEW_DIRECTORY`. The output path must be unused.

## Open acceptance

Completed features: **zero**. This bounded semantic projection is not a qualified feature family or a writer. Same-family holdouts, other axis values, copy, rotation, alternate frames, wider history layouts, complete strict projection, independent native writing and vendor conversion acceptance remain open. Original `CheckClasses`, native grammar/writer registration and generic prism/history readers are unchanged. Strict decode still rejects `Native Fusion projection requires a sketch followed by one extrusion`.

`FeatureKind` already exceeds the declaration splitting baseline. Adding the necessary canonical `MOVE` member and `KMove` compatibility alias changes its measured count from 45 to 47. This debt is explicit and unsuppressed; it is not included in the otherwise passing bounded source steering result. Root owns any delivery gate resolution.
