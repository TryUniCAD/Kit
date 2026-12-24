# Save As renames the document that must be closed

Expected: a title read when a new part is created still closes that part after it is
saved, and `OpenDoc6` then reads the file.

Actual: `SaveAs` changes the title from `Part1` to the file name. `QuitDoc` with the old
title does nothing and reports nothing. `OpenDoc6` returns the document that is still
open, with error 0 and warning 128 (`swFileLoadWarning_AlreadyOpen`). Every value then
looks right but was read from the live document, not from the file.

Read the title immediately before closing. Require `GetDocumentCount` to be 0 before
reopening, and refuse any open warning. Seen in SOLIDWORKS 2026 SP4
[boss direction captures](../../../Changes/Research/Working/Offline/PrincipalBossDirectionCaptures.md).
