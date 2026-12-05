# Catalogue reader evidence in programme runs

The installed CLI reader-session acceptance probe follows the continuous SOLIDWORKS programme output layout.
It checks the published programme result, the final chunk snapshot hash, and the matching live catalogue report.
It reads the resident reader report and controller ledger from the programme's `Catalogue` subdirectory.
The existing controller completion, reader lifetime, memory, neutral-document equality, and distinct-job reuse checks remain mandatory.

Run the existing `tests/CliResearch/ReaderSession/CatalogueTests.py::CheckCatalogue` case through the complete merge-queue test suite.
The probe uses the installed CLI and a separate candidate research checkout.
It does not change application verification or conversion acceptance requirements.

Source inspection at PR #468 head `698082d3c15df593a2a8e53355427c57909cc667` identified the obsolete top-level evidence paths.
The [failed candidate run](https://github.com/TryUniCAD/Kit/actions/runs/47550809577/job/145770190434) reached that obsolete report read.
Its captured child output was absent from the job log and uploaded shard report.
This repair has not rerun native applications.
Current-revision configured review and merge-queue acceptance remain required.
