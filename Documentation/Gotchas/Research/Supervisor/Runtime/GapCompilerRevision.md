# A gap worker can reject a valid owner variant

Matching capture stamps across receipts do not guarantee that the local
worker implements the same recipe options. In a training replay the gap
worker at `067c4ec98a` rejected an inch variant that the owner at `b152face`
recompiled exactly. A historical capture tree can differ from both.

[Pin the owner compiler](../../../../Changes/Research/Working/Offline/PinnedGapCompiler.md)
before replay. Preserve the recorded stamp and check all cases against that
one compiler. Selecting whichever compiler passes would conceal mismatches.
