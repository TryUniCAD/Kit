# Compare typed and stored Fusion ACT bytes

Use this offline procedure to investigate a changed ACT record in the [B08 sample](../../../re/Fusion/ActExtent/Corpus.json).
It reads committed blobs from `7034e58a5500b78d31d88c7cb1ba30f018397d9e`.
The checkout needs Python 3.14, complete Git history and the locked dependencies.
Keep outputs private. The procedure does not launch a CAD application or write a CAD archive.

## Reproduce the comparison

Run these commands from the repository root. Start a new output directory for each run.

```sh
study=re/Fusion/ActExtent
out="$(mktemp -d)"
uv run --locked --python 3.14 python -I -B "$study/Compare.py" \
  --expect "$study/Evidence/Report.json" --output "$out/Comparison"
```

[Compare.py](../../../re/Fusion/ActExtent/Compare.py) refuses an existing output or different expected bytes.
Omit `--expect` to inspect a new measurement separately.
The output contains three files.

| File           | What to check                                                                        |
| -------------- | ------------------------------------------------------------------------------------ |
| `Report.json`  | Archive and pair measurements, exclusions, failed guards and counterexamples         |
| `Traces.json`  | Per-record boundaries, fields, fingerprints, owner evidence and reasons for refusals |
| `Receipt.json` | Checkout revision, Python, SDK, Fusion resources, research tools and output digests  |

Verify the report and trace hashes against the receipt.
The [recorded receipt](../../../re/Fusion/ActExtent/Evidence/Receipt.json) describes the tested implementation at `49eba9f13ae63234da9f811e6c272968afd9e4fa`.
A later checkout can reproduce the report with a different receipt.
The [process tests](../../../tests/Research/Archives/FusionActExtent/ExtentTests.py) also recompute each trace digest after loading the JSON.

## Read the byte ranges

All positions are zero-based, end-exclusive offsets in the uncompressed ACT `BulkStream.dat`.
The [campaign audit](../../../re/CadCampaign20261204/FusionActTail/AuditAct.py) checks typed prefixes and exact reconstruction of metadata and bulk data.
The [additional checks](../../../re/Fusion/ActExtent/Extents.py) walk record headers, frames and contiguous members against the ZIP member.
They independently count 183 revision maps and their following identifiers using the existing counted-text inference reader.
This reader checks printable ASCII content in the selected ASCII and UTF-16LE fields. Other text needs separate evidence.

For the Scale factor edit, object 9 starts at byte 2,819.
Its header occupies 15 bytes. Its typed payload starts at 2,834.
The six-byte frame ends at 2,840. A four-byte count and four role-value pairs occupy 368 bytes, ending at 3,208.
The identifier ends at 3,222. The index ends at 3,224.
Only 388 of the 390 indexed payload bytes belong to typed members and their frame.
The appearance and geometry revisions changed. The earlier component name lost one UTF-16 unit, shifting the whole final record back two bytes.

## Test competing explanations

Match the ordered primary record identities and resolved classes.
Require a single ACT component name and unchanged schemas, frame widths, header widths and non-name field widths.
Check every record displacement. A numeric type code can change with its local class table.
Treat the previous sample as a reference export. It does not expose a live allocation or prove which save supplied an initial buffer.

Let `T` be the typed end and `L` the physical length of the reference bulk.
Let `d` be twice the change in counted UTF-16 name units.
Compare the predicted typed end `T + d` and physical end `max(L, T + d)` with both measured ends.
The predicted residual is `max(0, L - T - d)`.
Compare suffix digests only for nonempty residuals.

The [report](../../../re/Fusion/ActExtent/Evidence/Report.json) records 24 comparisons across 36 archives plus one foreign body control.
Twenty-one pairs met the conditions. All 21 matched this bounded length prediction.
Seventeen had verified final record owners in both archives. Sixteen also matched persistent body UUIDs.
The other four structurally comparable pairs have unresolved graph or body history evidence.

| Control                                         | What it distinguishes                                                                                                 |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Circular count and Scale factor                 | Verified driving edits shifted the last record without changing its typed width.                                      |
| Offset start, unequal axis and two-sided drafts | Compare each edit and final restore to its original baseline. The revision values changed with zero residual.         |
| Draft and rectangle resaves                     | Both names stayed at eight units. The draft retained two bytes with a new digest. The rectangle retained none.        |
| Journal resave                                  | A shorter name and two residual bytes also occur without a deliberate parameter edit.                                 |
| Root and subassembly cloud saves                | Equal-length sanitized fixtures grew four and two bytes. A fixed prior capacity predicts impossible negative lengths. |
| Sketch to extrusion                             | A 25-byte table increase and a 403-byte new record explain the 428-byte growth. Refuse the unchanged-roster formula.  |
| Reference update                                | A 934-byte record replaced another of the same size. Equal record counts and stream lengths conceal different owners. |
| Four-component assembly                         | Reject the single-name inference even though the observed residual is two bytes.                                      |
| Separate offset control                         | The same final target number and storage length occur with a different persistent body UUID. Reject that pairing.     |

The [predictions](../../../re/Fusion/ActExtent/Predictions.json) were frozen at `4b85529e08ad936a176f443e0b4c75ae21572a5b` before inspecting the reserved ACT streams.
The five draft contrasts and one subassembly save belong to this study's reserved sample.
Their capture lineages remain unchanged. No product holdouts were consumed.
The four eligible nonempty suffix comparisons all contradicted copying the prior suffix.
The one- and two-unit growth cases have no verified graph owner.
No case establishes a general allocation rule, permissible residual values or permission to discard bytes.

## Check provenance and strict decoding

[Inputs.py](../../../re/Fusion/ActExtent/Inputs.py) checks the source receipts and joins the five contrast exports to the [owner](../../../re/CadCampaign20261204/FusionActTail/OwnerBoundary/Evidence/Report.json) and [admission](../../../re/CadCampaign20261204/FusionActTail/Admission/Evidence/AdmissionFacts.json) records by digest.
It preserves the original area failure and the later bounded area and pose result.
The [loader observations](../../../re/CadCampaign20261205/ActStorage/LoaderFacts.json) and [single Move pilot](../../../re/CadCampaign20261205/ActStorage/NativeOutcome.json) remain separate evidence.
The 44 historical archives and [seven edited-audit inputs](../../../re/Fusion/ActExtent/Forge.json) overlap by three hashes.
All 48 distinct hashes are excluded. The new selection retains the original discovery and quarantine labels.

To verify the parent inventory, use the [research CLI](../ResearchCommandLine.md) from a separate installation and a trusted research checkout.

```sh
kit research --root "$PWD" corpus snapshot --revision 7034e58a5500b78d31d88c7cb1ba30f018397d9e --manifest "$out/All.json"
kit research --root "$PWD" corpus check --manifest "$out/All.json"
```

Each row of the study manifest must equal the corresponding row of that full inventory.
Use the study manifest for a separate strict reader batch.

```sh
uv run --locked --python 3.14 python - "$out/Strict" <<'PY'
import json
from pathlib import Path
import subprocess
import sys

manifest = Path("re/Fusion/ActExtent/Corpus.json").resolve()
args = ["kit", "research", "--offline", "--root", str(Path.cwd()), "fusion",
        "--manifest", str(manifest), "--output", sys.argv[1]]
for asset in json.loads(manifest.read_bytes())["assets"]:
    args.extend(["--asset", asset["path"]])
sys.exit(subprocess.run(args, check=False).returncode)
PY
```

The [recorded batch](../../../re/Fusion/ActExtent/Evidence/Verification.json) exited 3 twice.
Inspect `summary.json` and retain each document with its receipt.
Sixteen inputs decoded strictly. Twenty-one were rejected. No partial fallback ran.
The [hole history check](../../Gotchas/Research/Readers/Hole/CircularPatternHoleRefusal.md) changed two circular pattern diagnostics on the integrated reader.
Every decode still lacks independent inventory and native acceptance.
The scalar repeat-save automation cannot observe the vendor's final write position or truncation step.
A separate authorized investigation would need that trace and independent native controls before promoting a rule.

## Check the residual and historical mirror fields

Use the same locked environment and complete Git history as above.
The [follow-up inventory](../../../re/Fusion/ActMirror/Corpus.json) pins inputs from `207bb542e8fe79c9f66c5ed56ad8907f68bf7a31`.
The historical comparison also needs the Git objects from `74a0bc353421c25f7a6c539897baadf593a05766`.

Run the replay from the repository root with an unused output path.

```sh
study=re/Fusion/ActMirror
out="$(mktemp -d)"
uv run --locked --python 3.14 python -I -B "$study/Replay.py" \
  --expect "$study/Evidence/Report.json" --output "$out/Replay"
```

Check the output report against the [field and storage evidence](../../Changes/Fusion/Records/FusionActMirror.md).
Expect ten resolved record owners, ten residual boundaries, 26 resave pairs and 19 older layouts.
The three current controls use the newer registrations.
The receipt binds the running checkout, inputs, tools and report digest.
On a mismatch, keep the old evidence and compare a separate run without `--expect`.
Check the source blobs and class versions before interpreting a different count.

For the strict batch, use the earlier CLI procedure with the follow-up manifest.
Select paths that contain `/FusionNative/Inputs/` or the word `mirror` anywhere in the path, ignoring case for the latter.
Keep partial fallback disabled. Expect exit 3 with three strict reads and 24 refusals.
Keep each decoded document with its receipt. No new native session runs in this procedure.
