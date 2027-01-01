# Nested sweep compression changes two decoded streams

Changing the outer archive encoder often leaves the decoded streams unchanged. A quarter-arc sweep contains two compressed model records inside those streams. The embedded section in `Config-0-ResolvedFeatures` and the wire world in `Config-0-GhostPartition` change together. Recompressing only the outer archive does not normalize them.

Regenerate both records in the same compression mode. Compare the entire ordered stream set in that mode before trying another one. Accepting a different encoder for each record would admit a mixed file that no single generation produced. The exact publication digest remains a separate requirement.

See the [compression observations](../../../../../re/solidworks/records/SweepWriter2026.md) and [mixed support case](../../../../../tests/Convert/Solidworks/PartConversion/SweepSolid/SweepGuardTests.py).
