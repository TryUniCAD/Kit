# Full coverage can still contain an unexpected path

An extra observation used to stop the check before counting matching paths. In a synthetic inventory with three correct entries and one unexpected path the first report showed zero matches.

The [complete observation check](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/OwnerPinCoverage.md) compares the shared paths first. It now reports three matches and one unexpected entry and still holds the result. Inspect the issues and full coverage counts before using the report.
