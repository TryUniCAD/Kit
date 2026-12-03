# Ten serial SOLIDWORKS research runs

Task `SolidWorksSerialTen`, owned by Stephen316 / Codex `/root`, executes ten depth variations of the existing supported cold line-loop blind-boss workflow. The isolated runtime combines main `c1dc7a0f593939302bd40912c0a3aedcaec06d4e`, resident-reader PR #461 at `f5edb8aeabaff0abcf641a05a1f760ecf15d3edf`, and semantic-reader PR #459 at `a9783984e21c62b9bd07537570a479d4dfa9f6ee`.

## Procedure

Run `re/solidworks/measurements/2026/SerialTen20261203/Run.py` with the locked Python 3.14 Windows environment and its `pywin32` dependency. The script retains the existing shared native mutex and fresh-process verification. It requires the registered licensed SOLIDWORKS installation and its standard English part template. Output goes to a new `.rescratch/SerialTen` directory. Existing output is refused.

Each run finishes before the next starts. One resident reader decodes the pinned Kit-generated seven-line source once per run. The existing native authoring oracle independently creates matching original and edited control parts through SOLIDWORKS sketch and extrusion APIs. The existing encoder pipeline generates original and edited candidates from its supported cold source. Native verification compares all four models, edits their driving dimensions, saves and reopens them in fresh processes, and brackets each batch with healthy controls. Independent polygon calculations check volumes, centers and topology. Generic measurement receipts are attached without changing qualification flags.

## Limits

This is a bounded research campaign. Its input to the writer is a Kit-generated cold part, not an arbitrary vendor-saved part. Native authoring and vendor-saved readback are measured separately. No wider feature support, source-to-target preservation, portable completeness, exact SDK publication, PR readiness or merge-group acceptance follows from a successful bounded run. The original qualification markers remain intact. Proprietary executables, templates and interop assemblies remain outside the repository.

The campaign is tracked in the existing [GitHub project](https://github.com/orgs/TryUniCAD/projects/1) and [planning links](../../../Planning/Links.json). Its evidence and final delivery remain pending until execution finishes.

## Verification

The native preflight passed at composite revision `d86620fc5070423e089d08db4a3eb36d8d008ff8`: SOLIDWORKS API build `34.4.1`, one healthy control and zero retained documents. The ten-run campaign has not yet completed. Final reports must retain actual failures and the exact tested source and script identities.
