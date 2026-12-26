# Write a proven read rule into a reader patch

A proven rule used to stop at its evidence: a person had to write the reader
change. `RuleToReader.py` now writes that change, checks it and leaves a patch
for review. It never commits, pushes, merges or deploys, and it calls no model.

## State of the rules

There are eight committed rule records.

| Rule | State | In the reader |
| --- | --- | --- |
| `source-owned-midplane` | proven on disclosed, separate parts; not blind | yes, written by hand |
| `retained-rectangular-extrusion`, `-v2` | no independent validation | not applicable |
| `principal-boss-direction` 1 to 4, `source-owned-extrusion-direction` | held | no |

**No committed rule is both proven and missing from the reader.** The tool is
therefore shown on the midplane rule, removed from a temporary copy of the reader
and written again. It gives no new conversion yet.

`ReaderRules/Holds.json` lists held rule families. It is needed because a local
store can call a rule validated while the project holds it, as one does for
`principal-boss-direction-4`. Releasing a hold is a reviewed change to that file.

## Behavior

- The rule must pass a fresh lookup in the existing store, which rechecks its
  record, evidence, implementation and gate history. The evidence level must be
  accepted explicitly when it is not blind.
- The rule must still give the measured values on the target reader.
- The change goes before each fallback that reports the same native code as
  `native:<code>`. The new code tests the proven container version, archive
  generation, native class, schema and operation codes. The patch makes each
  decoded operation carry the first three, because the reader did not keep them.
- A patch may only fill a value that the reader did not have, on parts inside the
  proven conditions. Any other difference, in any part, refuses it.
  The hash that the reader stores of the whole document may change only with it.
- The existing repair checks also run: file scope, no recipe names, and stage
  replay before and after.
- `Change.patch` and `Receipt.json` appear together or not at all. A new run first
  withdraws the earlier patch for the same rule and reader. A killed run leaves no
  patch, unless it was killed after every check passed and the patch was complete.
  The next run clears its work folder.

## Verification

`CheckRuleToReader.py` covers a proven rule, a kill during the work, a kill just
before publication, a repeated run, a rule already in the reader, a failed replay,
a conflicting value, a stale rule, a held rule, an unproven rule, a withdrawn rule
and altered evidence. It also requires that the patched reader keeps the native code
when any structured condition differs. It uses the `extrude-midplane` captures.

One run used the whole frozen registry: 196 recipes and 2,727 parts, about 35
minutes with two processes. Only the 32 `extrude-midplane` parts changed, no part
stopped, and the patch was byte-identical to the one from the short replay. The
reserved recipe and the five revolve recipes were left out.

## Limitations

- The generated code is stricter than the hand-written mapping in the live reader,
  which tests only the end code. The two were not compared on other operations.
- Only a rule with one coded field can be written, and only where the reader
  already carries the native code. A rule for a length or a direction is refused:
  its record does not state the typed source path as data, only as Python code.
- `conditions_for_reviewer` in the receipt holds the rule's free text restrictions,
  such as "single join". No code tests them, so a reviewer must judge them.
- The part comparison leaves out B-rep and tessellation data.
- `--recipe` limits the replay. The receipt records the limit.
- Native acceptance is not established by any of this.

## What the writer side still needs

Nothing was built for the writer, because existing code does not make it small.

1. A write rule. The gate requires `write_rule: false` and the store refuses a
   lookup for writing. A read rule shows what a saved code means, not which fields
   SOLIDWORKS needs in order to load and rebuild it.
2. A constructor for each end type. `MakeBlindParam` and `MakeBlindMut` build only
   a blind end specification and clear its other fields.
3. Admission of the neutral value. `RequireBossDef` refuses every end other than
   blind, every symmetric boss and every direction other than +Z.
4. Measured acceptance: load, rebuild, edit and save the written file in
   SOLIDWORKS. This tool has no such step and must not claim it.

See also [a job handle gotcha](../../../../Gotchas/Research/Automation/ClosingAJobHandleEndsItsOwnProcess.md).
