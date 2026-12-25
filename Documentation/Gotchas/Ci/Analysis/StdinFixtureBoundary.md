# Fixture arguments can introduce filesystem access

## Expectation

A process fixture accepts test data without granting its caller arbitrary file reads.

## Actual behavior

The initial trusted-transition child read its JSON fixture from an unrestricted command-line path. The current-head JavaScript scan reported `js/path-injection` at that read in [the retained scan](https://github.com/TryUniCAD/Kit/actions/runs/49538024370/job/152519984927). Being a test helper does not establish a filesystem boundary.

## Repair and evidence

The parent sends JSON through stdin. The child reads only descriptor zero and rejects additional command-line arguments. The real Node process driver preserves both acceptance cases and all 28 altered or failed-condition refusals, and additionally verifies refusal of a fixture-path argument. No scan or production verifier condition was changed. Fresh hosted CodeQL remains required.
