# Catalogue capacity fixture with shared reader headroom

The complete catalogue process fixture now leaves 768 MiB for the resident reader when selecting a deliberately high user reserve. It verifies that the generated private supervisor configuration reaches exactly the existing 1,048,576 MiB maximum. All original progress, queued-state, waiting-evidence and zero-attempt assertions remain enabled. The installed-reader overflow-refusal process check is unchanged.

This changes the fixture for the existing shared-reader reservation contract. Runtime behavior, accepted reserve limits, saved configurations and CAD qualification boundaries are unchanged. No new option is introduced.

The first native queue candidate failed the older fixture in [shard 1](https://github.com/TryUniCAD/Kit/actions/runs/47329835850/job/145031039850). The repair is formatted and reviewed locally; fresh hosted CI, configured approval and a new native queue candidate remain required. No local tests were run for this repair.

See [the fixture headroom gotcha](../../../../Gotchas/Research/Supervisor/Readers/ReaderReserveNeedsFixtureHeadroom.md) and [the catalogue delivery](SolidworksCatalogueResident.md).
