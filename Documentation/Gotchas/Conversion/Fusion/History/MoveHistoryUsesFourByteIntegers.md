# Move history uses four-byte integers

The existing bounded `ReadAsmHistory` accepts an eight-byte integer history profile. The two current Move archives use `ASM BinaryFile4`, version 23200, root count two and flags three, despite having the same typed three-slot relationship needed for a before/after proof. The generic reader's refusal must not be bypassed by reinterpreting their integers at width eight.

`Moves/MoveAsmHistory.py` reads only the measured width-four layout through existing typed framing and state primitives. It requires the complete three-slot lifecycle, a closed byte extent, exact feature start/end history ids, a complete previous-state inventory and reversible record aliases. The prior body is reordered only inside an immutable validation view; source ordinals and archived bytes remain intact. Extra slots and mismatched native history bounds refuse projection.

The original eight-byte history reader is unchanged. Existing Scale and saved-schema archive integration remains part of compatibility verification. [The evidence](../../../../../re/CadCampaign20261204/FusionMoveSemantics/Evidence/ProcessChecks.json) distinguishes those checks from native writing or broad history acceptance.
