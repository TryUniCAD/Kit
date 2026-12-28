# Reader stop evidence in repair tickets

Run the existing gap export after the reader investigation finishes. For a
new investigation ticket, inspect `gap.investigation` in the ticket JSON
included in the repair prompt. The original stage, reason, owner and field
identify the ranked observation. The message remains the worker's hypothesis.

Use `reproduced_on` to find the measured examples in the frozen registry's
`Files.json` by SHA-256. These hashes are the intersection of the reported
reproductions and the selected recipe's archives. The broader gap roster
remains in `gap.source_hashes`. Up to three examples give a reader module
and line for a matching file. A stream and offsets appear only when the
worker supplied a bounded location. A missing example means the report
provided no usable location for those frozen files.

The exporter includes these details in the ticket identity and rechecks them
before publication. Existing bound tickets retain their original contents.
Direct tool repairs are unchanged. The locations are diagnostic leads.
They confer no repair credit, permission to capture or evidence of conversion.

## Verification

Three private training investigations on the previous exporter produced
six frozen files. Each ticket contained a hypothesis and report digest.
None of the three dispatcher prompts contained the original failure reason.

With this change, fresh worker processes reproduced each stop on both
training files for boundary cut, cross break and flat pattern. A private
ledger with synthetic sessions and a three-plan registry exported each
ticket twice with the same binding. The installed dispatcher selected all
three tickets. Each rendered prompt contained the exact reason. Its
reported example matched the frozen source hash, reader line and stream
offsets. No model or native application ran in this check. Repair
acceptance, billing and full registry selection remain unverified.
