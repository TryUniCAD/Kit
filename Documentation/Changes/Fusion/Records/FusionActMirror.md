# Check retained ACT bytes and historical mirror fields

[B08-FusionActMirror](../../../../re/Fusion/ActMirror/Register.json) adds an [offline replay](../../../Tasks/Research/CompareFusionAct.md#check-the-residual-and-historical-mirror-fields).
Use it to distinguish the last typed field from the physical end of the ACT bulk stream.
The strict reader and writer have no changes.

## ACT storage

Each of the four edited saves has a shorter component name.
The counted UTF-16 string in object 2 decreases from nine units to eight.
The following records move back two bytes. No other field width changes.
The bulk length stays fixed, leaving two bytes after the counted identifier.

| Edits                                     | Typed end | Physical end |
| ----------------------------------------- | --------: | -----------: |
| Hole diameter, hole depth and face offset |     3,222 |        3,224 |
| Mirror seed width                         |     3,650 |        3,652 |

Offsets are zero-based and exclude the end byte.
The six residuals from [the earlier study](../../../../re/Fusion/ActExtent/Evidence/Report.json) also have two bytes each.
In all ten streams, removing the suffix or inverting its bits preserved the metadata and every typed record.
Removing one more byte truncated the identifier and the decoder refused it.
These interventions ran in memory against Kit.

The [loader observations](../../../../re/CadCampaign20261205/ActStorage/LoaderFacts.json) distinguish the loaded stream size from its cursor.
The save operation uses that size to initialize the new part.
Retained storage explains the measured extent. The final package write and the source of the values remain unobserved.

In [26 resave pairs](../../../../re/Fusion/ActMirror/Evidence/Report.json), the original and reconstructed inputs had identical ACT metadata and bulk bytes.
Both resaves followed the same length rule, including the three designs with multiple component names.
Twenty pairs lost one name unit. Two retained an existing suffix and four had none.
Of the 22 pairs with suffixes, 13 had different values.
The sphere and transient holder had equal final typed payloads and different suffixes.
No pair had identical complete typed output prefixes. The [prediction](../../../../re/Fusion/ActMirror/Predictions.json) about that stronger condition remains untested.

## Record owners

[The ownership check](../../../../re/Fusion/ActMirror/Owners.py) binds 70 revision maps in the ten archives that the earlier graph check refused.
Sixty bind through local table entries. Ten bind through linked instances and their referenced tables.
The link token selects the asset context. The same identifier can occur in multiple assets.
The updated root ends with referenced table 16. Instance 8 links that table to revision record 11.
The assembly pair uses journal body 591. The two cylinder histories use body 261.
In each pair the serializer handle changes from 0 to 1.
Removing body histories or breaking the linked asset identity caused all ten ownership checks to refuse.

These results describe the typed records. They assign no semantic owner to the suffix.
They do not resolve a remote document or qualify the full assembly graph.

## Mirror schemas

The [field check](../../../../re/Fusion/ActMirror/Schemas.py) compares saved groups with [Fusion 2706.1.17 registrations](../../../../re/Fusion/LocalOracle/Reflection/Versions.json).
It checks the 15 [historical mirrors](../../Ci/Testing/Refusals/MirrorSchemaDiagnostics.md), four other old designs and three current controls.
Five archives changed since the historical census. Their Design, ACT and Browser metadata and bulk streams still match exactly.
The replay verifies both sets of Git objects.

| Class                     | Older → current | Older groups | Observed difference                                                                                   |
| ------------------------- | --------------- | -----------: | ----------------------------------------------------------------------------------------------------- |
| `BaseOccurrencePathValue` | 4 → 5           |           32 | A vector of unsigned indices becomes a passive path with instance IDs. Eight vectors contain indices. |
| `ComponentBaseInstance`   | 10 → 11         |           26 | The current layout adds `initialTransform`.                                                           |
| `DRMatrix`                | 15 → 16         |           28 | A double for `arcLengthForPeriodicFace` becomes a reference.                                          |
| `PMISettings`             | 2 → 4           |           19 | The current layout adds precision, two zero display options and two general note settings.            |
| `Parameter`               | 9 → 10          |           85 | The current layout adds `isExternal`.                                                                 |

The historical layouts reproduced all 19 Design streams exactly.
For each stream, the replay substitutes one current layout while keeping the saved version number.
Four substitutions per file failed to decode. The [path substitution](../../../Gotchas/Conversion/Fusion/Records/Storage/OccurrencePathWireAlias.md) reproduced every byte with different fields.
The actual assembly resave preserved eight path sequences, including five nonempty sequences.
Four nonidentity placements and one identity placement matched the new initial transforms.
Three zero arc lengths became null references. Six parameters had false external flags.
These observations do not define migration defaults for other documents.

## Verification

At `3b4ffe33e6e7ef702d615deecbc49dfb51eb8fd1`, two Python 3.14.6 runs produced identical [reports](../../../../re/Fusion/ActMirror/Evidence/Report.json) and [receipts](../../../../re/Fusion/ActMirror/Evidence/Receipt.json).
The [inventory](../../../../re/Fusion/ActMirror/Corpus.json) contains 140 discovery or quarantine archives.
Three reserved comparisons used a nested occurrence, an offset plane and a rectangle from separate studies.
No unused product holdouts were consumed.

The [strict CLI batch](../../../../re/Fusion/ActMirror/Evidence/Strict.json) returned exit 3.
Three baselines decoded. All 24 refusals remained explicit, with no partial reads or reader errors.
The [process check](../../../../tests/Research/Archives/FusionActExtent/ActMirrorTests.py) runs in the shared candidate suite.

Two status requests to the native host timed out. No new Fusion session ran.
The [prior removal experiment](../../../../re/CadCampaign20261205/ActStorage/NativeOutcome.json) covers one Move save only.
The four edited saves still require native controls, driving edits, restoration and reopen checks.
No permitted suffix values, feature migration, writing or native conversion acceptance follow from these results.
