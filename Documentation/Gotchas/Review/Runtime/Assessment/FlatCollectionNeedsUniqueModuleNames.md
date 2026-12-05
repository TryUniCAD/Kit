# Flat collection needs unique module names

A uniquely located test file was expected to collect independently. The repository's existing pytest import mode imported `tests/CliResearch/Comparison/PathBoundaryTests.py` first, then rejected the new reviewer file with the same basename as an import mismatch.

Use a unique semantic basename for the new module. The reviewer output checks now live in `TransportOutputTests.py`. Preserve the existing comparison module, pytest import mode and complete collection gate. Focused test execution alone does not detect this whole-suite collision.
