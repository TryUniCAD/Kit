# Additive schema changes alter historical report seals

Expected: adding supported vocabulary leaves existing measured CAD reports comparable.

Observed on queue candidate `60bbae7520fa6e11a4d1cb89dc31f92fad9cc6cc`: eight ordinary boss reports gained `second_depth_display=None`, `start_display=None`, `start_reversed=False`, and `start_mode=0`. Assert these defaults before removing them solely from the historical report comparison. The resulting original SHA-256 remains `439f6fd2d7d8c3743a3bf16cda984531101f3420742fb5aa4751658296d47817`.

Fusion's encoded state gained seven API attribute class vocabulary records in each of `Segments[1].Profile.Classes` and `Segments[2].Profile.Classes` (275 instead of 268 classes). Structural comparison after removing only these vocabulary declarations matches the former state exactly. Actual typed state transport and its contract checks remain unchanged. Its JSON grew from 3,201,354 to 3,218,796 bytes, changing the state hash from `c10329e35264b5862fd031b8023d5189d6ba815b23b25d2e398ca78462c4ecbe` to `63e0951def5756efdc49ba0c569115efc040645d72052ac16b7cf35be5dad5e2`. Assert the exact new size and hash before normalizing those two report diagnostics to the historical values. All other report bytes retain the original seal `8fb0b77a5d097c95119649ab550a3718b93f567d9652b8f6b40cc956cd1f65e2`.

Do not refresh a seal from unexplained output. Trace the structural difference and require the new state exactly. These checks cover offline compatibility, not native output acceptance.

[Failed candidate execution](https://github.com/TryUniCAD/Kit/actions/runs/47519619014)

The same vocabulary expansion affects historical P03 neutral documents, P04 typed cut state, and signed journal state. `re/automation/LegacyEvidence/Vocabulary.py` compares each added schema with the current encoded vocabulary, then removes only those declarations from a copy used for historical fingerprints. It preserves current contract and native readback checks. P04 ordinary boss reports have eleven captures; P01/P03 reports have eight. Both preserve their original whole-report hashes after checking exact default fields.

Keep mutations outside assertions. Python optimization removes assertion expressions; explicit checks must preserve the normalization invariants in both execution modes.
