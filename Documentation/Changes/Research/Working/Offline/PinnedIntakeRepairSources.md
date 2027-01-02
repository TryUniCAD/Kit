# Accept pinned intake parts as repair sources

`GapRepairLink.py` refused every gap that came from the gap intake, because it accepted
only parts that Git tracks. Intake parts are deliberately not committed. A part that the
configured intake pinned now counts as a proven source.

## Behavior

A ranked source inside the intake state folder is accepted when all of these hold:

- The ranking belongs to the current batch in `Current.json`.
- The path is the reader's part copy, named by the hash that the ranking records.
- `Current.json` still lists that hash.
- No name that the part arrived under is reserved. This covers the reserved words, the
  corpus manifest and the recipe list given with `--reserved`.
- The hash is not reserved, and no reserved repository part has the same bytes.
- Neither copy is redirected by a link, and the bytes of both match the hash.

The search skips matching recipes with missing capture tool records. Exactly one complete
recipe must remain, regardless of the order in which the plans appear.

`ReaderStopWorker.py` already applied most of these rules, so the link uses the same gate.
Just before a ticket is published, the link reads the registry records, the investigation,
the sources and every reservation again. It refuses if any of them changed. An existing ticket
faces the current reservations and owner holds each time it is handed to the dispatcher. A
reservation that appears while a repair runs ends the repair, with the model below it.
If a watched input changes and the ticket cannot be verified again, the supervisor stops
the dispatcher and its model immediately. Even a temporary export failure holds that
attempt. A later attempt must pass the current checks.

The ticket does not contain the intake part, its name or its path. As before, it holds only
registry captures whose hash belongs to the gap, in a folder outside the checkout.

`GapModelRepair.py` remembers why a gap was refused. That memory ignored the link and the
intake, so a repaired link would never have been asked again. It now remembers only refusals
that rest on recorded inputs, such as a reserved name or a recipe that does not match. They
lapse when the link's checkout, the ranking, the intake snapshot, the corpus manifest, the reserved list or a
registry record changes. A refusal that rests on the state of a file, a checkout or a running
job is never remembered, so a repaired part copy is accepted at the next pass.

## Configuration

None. The link reads the `intake` section of the gap configuration. A configuration without
that section accepts tracked files only.

## Verification

On Windows, `CheckGapRepairLink.py` covers the accepted source and each refusal, with real
junctions and symbolic links. Reservations, registry records and owner holds also change during an
export and after it.
`CheckGapModelRepair.py` sends an intake gap through the real dispatcher with a fake provider.
The Windows `failed_proof` run stopped the model on an invalid reservation list and
refused to start it again after the list was corrected to reserve the active recipe.

The Windows `manifest_release` run refused the same reserved hash twice. Removing only
the temporary holdout row from a private corpus manifest allowed one fake provider start.

The Windows `missing_tools` run made no calls when all three matches lacked capture tool
records. Restoring only the middle recipe's record allowed one fake provider start.

A dry run on a copy of the live store, with a fake agent, proved the sources of all 25 gaps.

## Limitations

None of the 25 gaps can become a ticket yet. These rules are unchanged:

- 19 gaps have no finished investigation, and 6 reports name no reader cause.
- Before the search fix, the registry refused all 25 even with a named cause. For 11, no capture
  matches a source. For 10, a matching recipe has a receipt without its capture tools. For 2,
  no single complete recipe matches. For 2, the recipe has captures outside the gap. The
  10 missing-record cases need a fresh count with the updated search.

A ticket for a part without a matching registry capture would have to give that part to the
repair agent, and so to a model provider. Registry repairs do not do that, so it needs a
decision by the owner.
