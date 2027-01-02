# Prepare a two-loop blind ring boss

B08-RingBoss connects a fresh neutral sketch to one ordinary forward blind
extrusion. The generated [paired radii](PairedRadiusSketch.md) share their
fixed construction point. Both radius drivers belong to the sketch and a
third driver, D1, belongs to the boss. The reader and writer retain the
same field definitions. The constructor uses fresh solver state, with
no saved chain, body partition or selected region.

## Use

The internal function `Core.Preparation.Ring.PrepareRing` accepts a
`CadDocument`, destination, write timestamp, optional `WriteOptions`
and an explicit keyword argument `MergeRequest=True`. The requested
merge flag belongs to the end specification. This first feature creates
one body and consumes no prior body. The destination selects the final
document identity. The returned `StockCandidate` holds the ten streams
and the generated container in memory. The function leaves the destination
untouched.

Use one fresh millimetre document, an active Default configuration and the
Front Plane. Both circles must name the same fixed construction point in
`solidworks.center_sketch_entity_id`. List the inner loop before the outer
loop in `closed_profile_entity_ids`. Give each circle an independent radius
relation and an exactly matching named literal. Use one forward blind
creation with a positive D1 depth and no selections. The
[example input](../../../../tests/Convert/Solidworks/RingBoss/MakeRingDoc.py)
shows the required owners. Text is placed on opposite sides of the centre.

The [annular input rules](../../../../re/solidworks/WriterResearch/AnnularBoss/AnnularModel.py)
and [blind records](../../../../re/solidworks/WriterResearch/AnnularBoss/BlindBossRecords.md)
guide construction. [Saved chains](../../../../re/solidworks/WriterResearch/AnnularBoss/ContourChains.md)
and [optional caches](../../../../re/solidworks/WriterResearch/AnnularBoss/EmptyContourCaches.md)
are distinct. Rebuilding the intended ring from an empty cold profile cache
still needs application evidence. Saved inputs, other end conditions, selected
regions, full SDK readback, publication and native acceptance remain open.

## Evidence

At `aea33d6014ce24e44ebaf40e990926c81761e150`, [Windows Python 3.13.0](../../../../re/solidworks/measurements/2026/GeneratedRingBossClassic01.json)
and [Windows Python 3.14.6](../../../../re/solidworks/measurements/2026/GeneratedRingBossModern01.json)
each built eight candidates. The inputs vary the two radii, centre and
depth. All 16 linked reads reached 19 roots and recovered the original
support, profile parent, three driving lengths and [keyword owners](../../../Gotchas/Conversion/Solidworks/Archive/Metadata/FramedKeywordXml.md).
All ten logical streams per input agreed between runtimes. The compressed
file hashes differed for all eight inputs. These observations cover the
generated graph only. The [integration cases](../../../../tests/Convert/Solidworks/RingBoss)
exercise reordered parameters, independent edits, unsupported inputs
and destination preservation through the shared queue.

[Millimetre rounding](../../../Gotchas/Conversion/Solidworks/Geometry/RingBoundsInMillimetres.md) can hide an invalid seam or an outer bound even when the stored metre coordinates appear usable. The planner checks the original millimetre geometry too. Four new refusal cases cover coincident X seams and either or both Y bounds. These inputs await shared queue execution.
