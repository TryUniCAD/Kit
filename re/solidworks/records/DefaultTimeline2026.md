# Default timeline records (2026-12-14)

## Question

Catalogue decodes of the 2026-12 capture runs leave 3.7–5.5% of neutral fields unresolved. Which
records carry that gap, and what do their bytes hold?

## Corpus

- Source: SOLIDWORKS 34.4.1.1011 parts captured by the research capture programme in `D:/Cg27A`
  runs Run13, Run17 and Run19–Run22. The parts stay in the gitignored capture store; this note
  records the method and the findings, not the files.
- Sample: 961 parts, at most two from each of 887 generator families
  (`DefaultTimeline2026/sample.py`, seed 7). `~$` SOLIDWORKS lock files are excluded. They are not
  parts, and the reader correctly refuses them.
- Reader: `convert.api.open_document` with B-rep and tessellation off
  (`DefaultTimeline2026/collect.py`), about 0.1 s for each part.

## Finding 1: observed default feature tree

In every sampled part, timeline rows 0–23 are the default entries of a new part. Their definitions
are `NativeFeatureDefinition`, which `re/automation/ReaderEvidence.py` reports as
`native_only_record`. Row 24 is the authored sketch row (`moProfileFeature_c`), also native only.
The authored feature after it (for example `ExtrusionFeature`) is typed. Observed on 961/961 sampled parts. This is corpus evidence, not loader confirmation or a rule for held-out inputs.

| row   | name                         | native class               | record bytes |
| ----- | ---------------------------- | -------------------------- | -----------: |
| 0     | Comments                     | `moCommentsFolder_c`       |          197 |
| 1     | Favorites                    | `moFavoriteFolder_c`       |          206 |
| 2     | History                      | `moHistoryFolder_c`        |          201 |
| 3     | Selection Sets               | `moSelectionSetFolder_c`   |          213 |
| 4     | Sensors                      | `moSensorFolder_c`         |          191 |
| 5     | Design Binder                | `moDocsFolder_c`           |          206 |
| 6     | Annotations                  | `moDetailCabinet_c`        |           84 |
| 7     | Notes                        | `moNotesAreaFtrFolder_c`   |          169 |
| 8     | Notes end tag                | (no class name)            |          403 |
| 9     | Surface Bodies               | `moSurfaceBodyFolder_c`    |          222 |
| 10    | Solid Bodies                 | `moSolidBodyFolder_c`      |          220 |
| 11    | Markups                      | `moInkMarkupFolder_c`      |          190 |
| 12    | Equations                    | `moEqnFolder_c`            |          199 |
| 13    | Material                     | `moMaterialFolder_c`       |          231 |
| 14    | Front Plane                  | `moRefPlane_c`             |          523 |
| 15    | Top Plane                    | (no class name)            |          566 |
| 16    | Right Plane                  | (no class name)            |          598 |
| 17    | Origin                       | `moOriginProfileFeature_c` |    929 or 900 |
| 18–22 | Lights, Ambient, Directional | (no class name)            |            0 |
| 23    | Exploded Views               | (no class name)            |            0 |

Rows 18–23 carry no record bytes. Their only content is the feature-manager XML properties, so
their observed gap includes a missing neutral type. This observation does not establish that no grammar is missing.

Every record has one fixed length across all 961 parts. The origin has two lengths: 900 bytes in
111 parts and 929 bytes in 850. Observed in this sample.

## Finding 2: what varies

`DefaultTimeline2026/classify.py` lists every byte span that differs between parts and tests each
span against the file modification time. `Spans.json` holds the full output.

| span kind                    | records                         | rule                                                                                                                                                                                                                             | status        |
| ---------------------------- | ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- |
| feature time candidate | rows 0–17 except 6 and 12 | Two little-endian unsigned 32-bit words. The archive stores the high word first. The classifier checks the first 60 records at most in each row and length group. | **partial** |
| reference index              | folders at offset 60–94         | `u16`. It differs between folders of one part and grows with the timeline length (for example 131 at 25 rows, 319 at 28 rows). This fits the archive map-counter rule in `archive/Segmentation.md`. It is bookkeeping, not intent. | **partial**   |
| small flag span              | 8 bytes in most folders, planes | 2–3 distinct values. Constant within 885 of 887 families.                                                                                                                                                                       | **not found** |
| plane display extent         | rows 14–16                      | `f64` metres. The pairs are ±0.55 × the driving model size, for example 0.060678 for a 110.32307 mm width and 0.032739 for a 59.5254 mm diameter. That is a display box 10% larger than the model.                               | **partial**   |
| origin flags                 | row 17, single bytes            | 2–9 distinct values, mostly constant within a family                                                                                                                                                                             | **not found** |

Annotations (row 6) and Equations (row 12) are byte-identical in all 961 parts. Observed in this sample.

### Feature timestamp order

[The inherited feature serializer](../WriterResearch/CmgrOpening.md#inherited-fields-and-first-allocation)
writes the high word at `0x4bb111a8` and the low word at `0x4bb111b7`.
Each word uses little-endian byte order. The [Windows FILETIME structure](https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-filetime)
puts the low word first in memory. The archive uses the same epoch and units.
[The classifier](DefaultTimeline2026/classify.py) converts the combined 100 ns count to UTC at microsecond precision.

[The P03 Comments trace](../WriterResearch/P03CandidateIntent/P03DefaultCommentsTrace.json)
places the two words at clear-stream bytes `[177,181)` and `[181,185)`.
The SDK retains `[30,227)` of `Contents/Config-0-ResolvedFeatures`.
The corresponding offsets are 147 and 151 in that slice.
[The physical record](../WriterResearch/ResolvedFolders.md#p03-comments-folder-contrast) starts at byte 6.
Its offsets differ from the SDK offsets.
The traced source words 31290486 and 4002673250 give `2026-11-14T20:30:04.861910Z`.
The embedded modification time is `2026-11-14T20:30:05Z`.
Reading these bytes as a single little-endian integer exceeds the Python datetime range.

**Partial correlation.** A `save_filetime@` tag requires at least 55 matches among the first 60 available records of the same index and length.
A match requires `0 <= filesystem mtime - feature time < 300` seconds.
[The historical spans](DefaultTimeline2026/Spans.json) omit individual times and match counts.
They cannot establish a 0.5–34 second lag across all 961 parts. The original filesystem times are unavailable here.

**Refuted for the traced layout.** The low-word-first interpretation failed the [discovery replay](DefaultTimeline2026/VerifyTimes.py).
Run this command from the repository root with the pinned Git objects available.

```sh
uv run --locked python re/solidworks/records/DefaultTimeline2026/VerifyTimes.py
```

[The discovery loader](../../automation/SolidworksCensusInputs.py) checks six P01, eight P03 and eleven P04 saves at
`466dcb172dfa3803463e07ccde963ba01671d200`.
The replay compares each candidate with the whole-second `modified_utc` in its own `docProps/core.xml`.
It makes no inference from checkout times.
Only matching row indexes, names and lengths contribute. The replay excludes 48 P03 row-name mismatches.
It counts each distinct offset once per matching record, including both offsets in the Notes end tag and the two Origin lengths.

| Interpretation | Fields | Lag in [0, 300) seconds | Datetime overflows |
| --- | ---: | ---: | ---: |
| SOLIDWORKS high word first | 377 | 202 | 0 |
| Windows low word first | 377 | 0 | 308 |

All 18 index, length and offset groups were represented.
Signed archive lags ranged from −0.781447 to +130.849624 seconds.
All 25 Comments times were within one second of the embedded clock.
Negative lags remain outside the classifier window. The replay never substitutes this clock for filesystem time.
The output digest covers sorted tuples of archive SHA-256, row key, length, offset and both signed lags in microseconds.
An unrepresentable alternate time contributes JSON `null`.
These discovery observations leave other owners, held-out records, timestamp generation and native acceptance open.

## Consequences

- The sampled folders appear to carry default structure. Their full semantics and variability remain
  unproven; the observed time and reference spans do not account for every field. C1 still applies: each constant field needs a typed owner from loader
  evidence before a writer can emit it.
- The plane extent is a candidate derived display value correlated with model bounds. By the playbook rule it
  must be derived from the loader's own computation or proven optional by a deletion experiment. It
  must never be fitted.
- More captures of these families may test, but do not by themselves establish, the candidate rules. The flag spans
  that do not vary need one-factor variants instead: units, material, scene, and a hidden or shown
  plane.

## Next actions

1. Loader analysis (phase B): find the `Serialize` slot of each folder class, `moRefPlane_c` and
   `moOriginProfileFeature_c` in `re/data/Serialization/SerializeMap.json`, and type every field.
   Name the flag spans and the origin bytes.
2. Deletion experiment: write a part with the plane extent set to zero and measure whether
   SOLIDWORKS recomputes it.
3. Reader: give the default rows typed neutral definitions (folder, principal plane, origin, light,
   exploded-view folder) so that they leave the `native_only_record` count.
4. Corpus: add one-factor families for the flag spans.

## Reproduce

```sh
python DefaultTimeline2026/sample.py 3000 pick.json
python DefaultTimeline2026/collect.py pick.json rows.jsonl
python DefaultTimeline2026/vary.py rows.jsonl
python DefaultTimeline2026/classify.py rows.jsonl Spans.json
```

Run `collect.py` with Kit's environment on the import path.
