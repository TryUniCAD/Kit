# Prepare a raised rectangular boss from two blind sketches

`B08-JoinedBoss` adds internal candidate preparation. The [example model](../../../../tests/Convert/Solidworks/JoinedBoss/MakeJoinedDoc.py) builds two axis-aligned rectangular profiles on the same canonical Front plane. The plate creates a body. The second feature joins it. Both depths start at that plane. A plate at 6 mm and a second end at 10 mm leave a 4 mm rise.

## Use

Pass the validated millimetre document, destination, archive time and write options to [PrepareJoined](../../../../src/convert/adapters/solidworks/Core/Preparation/Joined/PrepareJoined.py). A memory sink needs a final Windows destination whose stem matches the document name. The return value contains streams and candidate bytes. It does not publish to the destination.

Use a single active Default configuration. Each ordered blind extrusion needs its own sketch and D1. Supply each length consistently in millimetres or metres on its feature and parameter. Keep every edge of the second profile strictly inside the plate and place the second end above it. Only the joined feature owns the remaining solid. Profiles must close exactly and cannot include unaccounted entities. Other end conditions, material assignments, imported solids, patterns and further steps are outside this route.

## Ownership

The [raised seed study](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternRaisedSeed2026.md) and [translated study](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/LocalLinearPatternPlacedStock2026.md) distinguish the input plate from the active result. The builder allocates both atoms, references the same plate in the body selector and [consumed array](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/JoinedConsumedAtom.md), and retires it only after checking the chain. It derives both header maps, the creation order and the keywords from that graph. No vendor files, captured rows or measured stream bytes enter construction.

## Evidence

The first [millimetre run](../../../../re/solidworks/measurements/2026/JoinedBossMillimetres01.json) at `ee8b2d149e1c6f87a2196f0bbf6b2b35fd2d977f` isolated a [one-step precision change](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/JoinedDepthPrecision.md) in D01X. With the original metre drivers at `97b1182c092b539db7bb8520293fc876d3fde050`, both translated designs matched the [five independent graph digests](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/measurements/2026/LocalLinearPatternPlacedStock01.json) per design. Those digests are offline comparisons. Neither the old pattern results nor any previous application measurements qualify the new archives.

At `64fc911338b1dd0e623a5a709b1aa135b27bcfe8`, [Python 3.13](../../../../re/solidworks/measurements/2026/JoinedBossClassic01.json) and [Python 3.14](../../../../re/solidworks/measurements/2026/JoinedBossModern01.json) each generated D01X, D02Y, JoinedIsland and ThinRise twice, raising the second end by 3.125 mm for the second output. Each receipt records the input bounds, depths, destination, epoch and archive and stream hashes. All eight cross-runtime pairs have identical ten decoded streams. All 16 reads recover 21 roots, two distinct body records, a reference to the retired plate and one active result. Only the resolved features and keywords differ after each edit. The original D01X and D02Y graphs still match all ten previous digests on each runtime.

[Shared conversion cases](../../../../tests/Convert/Solidworks/JoinedBoss) cover the feature chain, metre precision, headers, body identity and refusals. Candidate execution and native acceptance remain open. No joined BREP reconstruction, new public writer, SOLIDWORKS open, edit, rebuild, save, reopen or catalogue qualification is claimed here.
