# One-handle radial candidates — partial

At reader revision `750c714b32e5476aa2367f84e2f77034e17664e3`, the previous
distance survey retained 214 unbound one-handle records. Its local inventory
`D:/Cg27A/TypedDistanceScan01.json` has SHA-256
`f8b189d6339cb136156e001d41855fb0a502e144403f0c0d8600f56abec4dec0`.
The associated `UnifiedProxies01/Documents.json` has SHA-256
`9040d38e610a0cddb7c89704f264bd05ce0cc50c8380823d70f2176a024a1e53`.
The survey reads the original corpus blobs and verifies each retained document
hash before using its snapshot. It uses no native CAD runtime.

`RadialCandidateSurvey.py` reports 198 candidates in which the one-handle
slot selects a marker in a bounded counted arc group, its marker has the
recorded four `-2` auxiliary fields, and both endpoint distances agree with
the display radius, or half the displayed diameter, within the survey
tolerance. Fourteen rows cannot be checked because the stored line count
exceeds the extracted markers; two cannot be checked because the following
arc count does not equal the extracted group size. Counts reflect this
specific retained inventory, not general acceptance.

For example, `ABRAZADERA DE CUBIERTA DE TURBINA.SLDPRT` sketch 23 D3 stores
76.2 mm, selects slot 3, and its candidate arc at decompressed offset 9092
has radius 38.1 mm. Its scalar begins at 10036. In the same sketch D1 and D2
select slots 1 and 0, with candidate radii 45.72 and 53.34 mm. A directly
declared `sgCircleDim` starts at 9228; the subsequent scalar records use a
compact class reference. These are correlations, not a decoded class map.

`CircularMembers.ReadDiameter` proves a narrower type-15 layout through a
typed archive cursor. This survey does not prove that the reused class tags
in the 198 candidates denote `sgCircleDim` and `sgArcHandle`, or that every
marker in a candidate group is correctly published as an arc. In particular,
the generic projection can currently call an arc-group marker a line. Do not
bind the candidates by value or change their geometry on this evidence alone.
The next step is to replay the archive allocations from a known parent cursor,
establish the class indices and first-operand type, and reconstruct the missing
marker boundaries before promoting a rule or reporting any decoder success.

## Conditional allocation experiment

`RadialAllocationHypothesis.py` tries a shorter dimension-header layout and
seeds the class counter from the compact tag immediately after the first
declared record. It also assumes the pre-existing class tags at the name and
arc handle are `moNodeName_c` and `sgArcHandle`. Under these assumptions the
ordinary archive cursor replays two adjacent, same-name circle-dimension
records and resolves both operands, including the escaped `-2` placeholder.
It found 23 streams in which that conditional replay closes and 128 of the
214 rows whose compact dimension and handle tokens match its inferred class
tags. Fourteen streams refused the trial. The seeds are not obtained from a
verified enclosing archive cursor, so these 128 are not independently typed
and this result must not drive production binding.

Every retained row belongs to an archive version 14000 part. The linked typed
reader `ReadNativeLink` accepts version 19000 only and refuses the ABRAZADERA
sample before traversal. A diagnostic attempt to apply its 19000 header grammar
to that older sample stopped on unresolved object reference 15, so it did not
supply a valid parent map. That version substitution is not a supported read.

In the ABRAZADERA sample, the two same-name records have the same local arc
handle but different stored scalars: 0.18482742898595117 m in the first
state and 0.09144 m in the second. Treating equal values as a prerequisite
would reject this example. The exact interpretation of the first scalar
remains unproved. Existing [versioned serializer evidence](../../data/Layouts/ClassLayoutsVersioned.json)
for `Dimension_c::Serialize` records that version 14000 omits the empty-name
byte that version 18000 writes. This supports the shorter base header in the
experiment, but does not supply the missing parent allocation map.

## Independent 14000 trace control

The retained `SegmentsVendorCojinete.json` trace independently records the
class allocations for the pinned COJINETE INFERIOR source. `RadialTraceCheck.py`
checks all 573 trace tags against its decompressed resolved-feature stream,
reconstructs the classes declared within the trace, and checks their 94
subsequent class references. The source blob SHA-256 is
`c9834f264bec844a19b605246f907f44104c5b97773938b124a93cef6c65fb90`; the
resolved stream SHA-256 is
`4772e6efceed53404c3db8bdbb79b1e78419fcd92d38c07f1baf6a83192e3ae7`.
The trace SHA-256 is
`762f746d61456152294b1a324166ba3967bfdc12ef1e27c5ce5db63f23829c4b`.

The traced definitions bind `sgArcHandle` to class index 199, `sgCircleDim`
to 207, and `sgEntHandle` to 213. The two retained sketch 25 driving rows
select slots 1 and 0: D1 is 66 mm with candidate radius 33 mm, and D2 is
64 mm with candidate radius 32 mm. Their handle tags at 8660 and 8946 are
traced as `sgArcHandle`; their second handles at 8672 and 8958 are traced as
`sgEntHandle`. The conditional replay independently infers the same two class
indices on this control. This corroborates the local hypothesis for that
source only; the trace is not a production class map or a general decoder.

A second retained 14000 trace covers Piston Ring KF. Its pinned source hash
is `9a8cf4bc4d41512785c2aa3f18eafcd8a51296683eaff75a6bd9f3c8dfe23128`,
its resolved stream hash is
`273723a6e24c78bc4c52473adb5af800f4a2984930a1183ffca063b30469d1fd`,
and the trace hash is
`1fba317f904c439fea274f5352fea33a985d4ce37d6ecfdf7e33d3fbe9b82aff`.
All 916 tags match the source, including 204 class references to definitions
within the trace. Its type-15 D1 and D2 rows independently identify their
`sgCircleDim`, `sgArcHandle`, and `sgEntHandle` classes. This second control
does not establish the type-3 layout or recover a general parent map.

Run with the source-pinned checkout and its Python environment:

```text
python -B re/solidworks/RadialCandidateSurvey.py D:/Cg27A/UnifiedProxies01 D:/Cg27A/TypedDistanceScan01.json
python -B re/solidworks/RadialAllocationHypothesis.py D:/Cg27A/UnifiedProxies01 D:/Cg27A/TypedDistanceScan01.json
python -B re/solidworks/RadialTraceCheck.py
```
