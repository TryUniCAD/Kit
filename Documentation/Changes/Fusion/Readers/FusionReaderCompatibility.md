# Preserve offset and independent-draft reader compatibility

PR #397 integrates PR #396 at `3f9a9c5b59b7f96cb7cf4a3df072df268af17408`. Merge #396 first. Their shared circular projection now retains independent two-sided draft dispatch and the bounded untapered offset-start path. Graph and extrusion validation preserve both the selected placement frame and the offset-admission option. Parameter binding retains the separately validated second taper while still requiring the offset's typed reciprocal role.

The offset-start family remains identity-XY, circular, untapered and read-only. Nonzero offset plus taper still fails the existing archive corruption guard. PR #397 separately qualifies a zero-offset draft control that PR #396 formerly refused. Combined coverage matches its exact digest `266af08c723ec7dbc67e97c3cddae7fff701c9342faf73da12edacce85ef89ea` to the independent measured draft corpus and checks all four drivers, material, source-backed solid geometry and JSON preservation. Placement and malformed-offset refusals remain enforced; the original refusal record remains historical.

Task `FusionReaderCompatibility`, bounded owner jdharcourt through this Codex follow-up, delivery `feat/decoded-cad-read-write-20261127`, prerequisite PR #396. Both original task scopes and unfinished native writing/acceptance requirements remain in the owning records. This integration does not add new native qualification or writer support.

On Python 3.14.7, 159 combined SDK/CLI and source-admission cases passed in 83.26 seconds. They cover offset controls and guards, independent XY drafts, principal-frame drafts, and rim SDK/CLI reads. Before reconciliation, the combined run exposed the formerly global draft-refusal assertion; the updated check now proves the exact separately qualified behavior rather than dropping that control. Planning source identities were merged without losing either PR's task/scope rows, and generated views were rebuilt. Current-head CI, review and native queue acceptance remain pending.

See [the admission gotcha](../../../Gotchas/Conversion/Fusion/Readers/OffsetDraftAdmission.md).
