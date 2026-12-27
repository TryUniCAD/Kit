# Historical DecisionWorker program pin comparison

Run the diagnostic from `re/automation/InferenceGrid/Authoring/Independent` with Python 3.14 and local Git. Supply the root of a candidate checkout, its full HEAD commit ID, and one or more explicit historical metadata files.

```powershell
python -B .\CompareProgramPins.py `
  --candidate-checkout 'C:\path\to\candidate' `
  --candidate-revision '<full-lowercase-head-commit>' `
  --history 'C:\private\history\Decision.json' `
  --history 'C:\private\history\Identity.json'
```

The command writes JSON to stdout. Exit code `0` means the diagnostic ran, including when hashes differ or evidence is unavailable. Invalid metadata, a mismatched HEAD, and an unavailable required Git object exit `2` with a diagnostic on stderr.

## Historical inputs

- `Decision.json` means the schema-version-1 `DecisionWorker` report. The comparison uses `gap`, `decision`, `reader_revision`, and `tools`. A per-tool pin is a recorded claim supplied by the caller. The diagnostic includes the SHA-256 of the historical metadata itself so the comparison can be traced to those exact input bytes.
- `Identity.json` means a copy of the JSON object in `gap_items.identity` for an offline `DecisionWorker` job. This is the identity object itself. `GapProgress.worker_pins` combines the command fingerprint with dependencies. `DecisionWorker.named_for` checks that aggregate with the retained-save state. An aggregate alone yields an empty tool comparison. The command accepts each explicit metadata file independently.

## Candidate comparison

The diagnostic reuses the local `GapIntake.py` dependency walker and reports its SHA-256 alongside the reference revision `74a0559fe8`. A Git-backed source view supplies only tracked regular blobs from the pinned commit. It allows peer Python sources, capture-tool Python and C# sources, recipe and program definitions, the two feature spec files, and the API snapshot. Candidate scripts are hashed or inspected as source text without execution. The worker's retained-state input is replaced by a marker and omitted from the resulting path pins. Historical paths use the same source scope independently of the current dependency walk. Deleted capture programs and former imports appear as `absent_at_candidate` when missing. A former import still present in Git receives a direct byte comparison.

- `tool_comparison` shows `unchanged`, `changed`, or `absent_at_candidate` for a recorded tool path within the source view. It compares exact byte hashes. A difference can include line endings if the historical checkout used different working-tree bytes.
- `candidate_program_paths_without_historical_pins` lists dependencies discoverable in the candidate for which the input has no comparable recorded hash. A listed path has unknown historical status.
- `unverifiable` accounts for the aggregate worker pin, tool pins outside the source view, and evidence. The CLI uses no historical command, ranking, archive, roster, returned-save paths, or corpus references. Dirty candidate working-tree bytes and symlink targets are outside the comparison. The reported reader revision is historical context. The candidate commit identifies the program source used for this comparison.

## Verification

```powershell
python -B .\CheckProgramPins.py
```

The smoke runs the CLI against a disposable synthetic Git checkout and synthetic historical metadata. It checks matching, changed, and absent tool pins, transitive source dependencies, capture program scope, exact commit bytes despite a dirty working-tree file, excluded payloads with deliberately unavailable Git blobs, and handling of an opaque job identity. It checks deterministic output and rejects a wrong revision, malformed hashes, duplicate keys, and an unavailable in-scope program blob. These are diagnostic checks. Unseen CAD validation and original-part retries remain open.
