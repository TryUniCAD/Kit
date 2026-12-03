# Resident reader in the SOLIDWORKS catalogue

`kit run solidworks` now owns one resident SDK reader during each supervisor invocation.
Controller rescan workers and native-authoring decode workers send their SOLIDWORKS jobs to that reader.
Fusion decoding retains its existing worker execution.
The selected checkout includes the resident reader dependency from PR #461 and the semantic repairs from PR #459.

## Use

Update the trusted research checkout and reinstall the CLI from that revision.
Ensure the saved run preset selects that checkout.
Run `kit run solidworks` with the existing catalogue or authoring options.
No additional user option is required.
The existing native host, application licensing and readiness requirements remain applicable.

The run retains `SolidworksReaderSession.json` with the reader PID, SDK revision, initialization count, request count and shutdown outcome.
Each accepted worker result records its reader identity and request ID.
Individual invocation records remain under `ReaderSessions/`.
Pause and exit close the owned reader.
Resume creates a new reader against the same required source revision.

## Boundaries

The run uses a private filesystem mailbox below its output directory.
Workers retain their ordinary controller sessions, input fingerprints, result validation and receipt intake.
Only scheduled SOLIDWORKS rescan and capture-decoding jobs inside the owned supervisor sessions can reach the reader.
Requests retain their controller deadlines.
SDK, format-data, reader-tool, research-source or checkout revision drift stops the reader.
There is no automatic process restart or fallback after a fatal failure.
Saved supervisor configuration remains unchanged; each invocation uses a derived private registry.

Catalogue entries without executable recipes remain visible as blocked work.
Exit status 2 continues to mean incomplete coverage.
Native verification still records separate measurements, controls and semantic comparisons.
Reader reuse does not establish support for additional CAD features or qualify native writers.

## Verification

Combined installed-command process checks and licensed native workflow verification are pending.
Current-head hosted CI, configured review and merge-group acceptance remain separate gates.
Task `SolidWorksCatalogueResident` records ownership, dependencies and the exit condition in [planning links](../../../../Planning/Links.json).
