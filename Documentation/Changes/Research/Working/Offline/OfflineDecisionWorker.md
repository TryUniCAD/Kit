# Offline decision worker

`DecisionWorker.py` answers the four gap decisions that had no worker in
`GapProgress.py`: `design_decision`, `identify_class`, `incomplete_controls` and
`missing_primitive`. It works offline with a pinned, read-only reader. It keeps
every gap open, authorizes no capture, claims no native acceptance and never calls
a model.

A fifth decision, `read_folder_record`, is described in [folder record outcome](FolderRecordOutcome.md).

## Behavior

- `design_decision` compares the retained saves of every candidate recipe. It names
  the field, offset and values that separate them, or the evidence that is missing.
- `identify_class` resolves the record's own class tag and names the exact offset of
  the tag and of the class definition. Otherwise the class stays unresolved.
- `incomplete_controls` lists the retained saves and writes a request for the missing
  driving edit and unit change. The request is identified by a hash of its content.
  Only an edit that the target feature itself owns counts as its driving edit. Edits of
  a supporting sketch or plane are listed under `edits_of_other_features`.
- `missing_primitive` checks existing recipes and capture programs first. Only when
  nothing fits does it write a draft from documented API calls. A draft leaves
  unknown arguments open and is marked as not run.
- A separating field is called proven only when it is a class tag in a field the
  reader names, or an integer equal to an independent native measurement for three or
  more recipes. The presence of a class proves nothing until every candidate has an
  edited save. Other differences are reported as leads. A live record matches a proven
  field only when its own tag lies in that field.
- `Decision.json` and `Decision.md` are published together. Equal inputs give equal
  bytes. An interrupted run can be repeated with the same output folder.
- An unresolved gap ends as `waiting_evidence`. A finding, request or draft ends as
  `completed`, which means the report is finished, not that the gap is closed.

`RecordClasses.py` holds the class walk. It is a separate module because
[an edit to `ClassIdentity.py` repeats every finished gap](../../../../Gotchas/Research/Tools/ClassIdentityBytesKeyFinishedGaps.md).
Two format facts shape the walk:
[class references need the map counter](../../../../Gotchas/Research/Readers/Records/ClassReferencesNeedTheMapCounter.md) and
[the first class definition depends on the seed](../../../../Gotchas/Research/Readers/Records/FirstClassDefinitionDependsOnTheSeed.md).

## Use

Add the same command under all four keys of `workers` in the gap configuration.
Replace the capitalized names with absolute paths:

```json
"design_decision": [
  "PYTHON", "-X", "utf8", "-B",
  "CHECKOUT/re/automation/InferenceGrid/Authoring/Independent/DecisionWorker.py",
  "--reader-root", "READER",
  "--reader-revision", "1a79a30326a9d241f4a913b9d3ac23ccf77114a8",
  "--output", "LIVE/Decisions",
  "--intake", "LIVE/Intake",
  "--captures", "ROSTER/Manifest.json"
]
```

Repeat the array for `identify_class`, `incomplete_controls` and `missing_primitive`.

- `--intake` is the `intake.state` folder. It uses the custody gate of
  [the reader stop worker](OfflineReaderStopWorker.md).
- `--captures` names a training-only capture roster and may be repeated. Each part's
  name, corpus, exposure and path are checked before it is opened, and its hash after.
  Without a roster the worker has no retained saves to compare.
  A save counts as a control only when its part passes the same gate and hash check.
  The same bytes under two names count as one save.
- The measurements beside a save must carry the roster hash, name the same recipe and list
  the file name, size and hash of the save. Name and size are compared before the open.
  A roster row with the wrong recipe is refused.
- A file with the exact size of any reserved part is refused before the open, whatever its
  name, roster hash and measurements claim. The sizes come from the corpus manifest, the Git
  index and the intake folder. An exposure store holds hashes only. When it reserves a part
  whose size none of these give, every roster save is refused.
- A field counts as proven only when it selects the right recipe for every listed save of
  every candidate, no save was refused and each candidate has at least two readable saves.
- A live record is matched to a recipe only through a save that passes, and never when two
  recipes hold it. Every live record of a gap needs such a match. A shared class alone
  leaves the gap undecided.
  Refused parts are listed under `refused_saves` with the reason.
- `--exposure-store DB` refuses parts that a reservation store holds.
- `--saves N` sets how many retained saves are searched for a separating field in each
  recipe. The default is 8. A field found this way is then checked against all listed saves.

The queue pins the worker, the roster file, the class walk, the API snapshot and every
recipe, capture program and specification under `CaptureTools`. It also pins what
the worker's own gate returns for each listed save: verified bytes, or the reason it was
refused. A reserved save is refused by its names and recorded hash and is never opened.
A save that appears, changes or goes away is new work, even when its size and time stay
the same. A change to any of these
repeats these jobs. Other workers still ignore recipe changes.

The queue passes its command to the worker in `GAP_COMMAND`. Before it decides, and again
before it publishes, the worker works out the same identity and holds the job if it differs.
A save or measurement that reads differently during the run also ends it with no report, even
if the first state returns.

Reading a store no longer renames jobs. SQLite makes an empty journal beside a store that is
only read, and deletes it again. The queue used to take that for a change.

If any usable part of a gap is refused, reserved or missing, the gap waits. It is never decided
from the remaining parts.

For `read_folder_record`, the worker continues in source hash order after an admitted source fails.
The report keeps records from fully read sources and lists failures under `refused`.
The gap stays open as `waiting_evidence` until every usable source can be read in full.
See [folder source read diagnostics](FolderDiagnostics/FolderSourceReadDiagnostics.md).

## Verification

On Windows with reader `1a79a30326a9d241f4a913b9d3ac23ccf77114a8`:

- `CheckDecisions.py` passed 16 of 16. It kills a worker, refuses reserved parts
  before they are opened, interrupts publication, repeats each report, exercises a
  draft and feeds eleven bad roster rows. It also changes, removes and reserves the
  edit, unit and baseline parts of a complete recipe. Each one was reported missing.
  A reader field absent from one record, and one unmatched record in a gap, both stay undecided.
  A seed sketch edit of `mirror-body` does not count as an edit of the mirror.
  A live record that matches no candidate recipe, or more than one, also leaves the gap undecided.
  So does a gap with one reserved part, and the check lists the files the identity pins.
- All 16 queued gaps ran through `GapProgress.py` in the live offline queue: 13
  `completed`, 3 `waiting_evidence`. All three `design_decision` gaps wait, because
  no reader field is established by every record of the gap.

Run the check with a finished ranking that holds all four decisions:

```sh
python -X utf8 -B re/automation/InferenceGrid/Authoring/Independent/CheckDecisions.py \
  --reader-root READER --reader-revision REVISION --ranking RANKING.json \
  --selection SELECTION.json --intake STATE --captures MANIFEST.json --output NEW_FOLDER
```

## Limitations

- Nothing has run in SOLIDWORKS. Requests and drafts are proposals for a native owner.
- The retained saves are training evidence. A resolved field still needs blind
  validation before a reader or writer rule may use it.
- None of the 16 queued gaps needed a draft. Drafts were exercised only with an altered
  owner record.

For folder record inspection, see the
[offline folder body probe](FolderDiagnostics/FolderBodyStopDiagnostics.md).
