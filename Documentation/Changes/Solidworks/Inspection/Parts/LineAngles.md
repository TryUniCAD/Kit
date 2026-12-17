# Directed sketch line angles

SW-AUTO-PIPELINE extends the SDK in #705. Run the pinned part reader and
inspect angle constraints. Short driving angle records require two line
slots and a corroborating line class. The directed turn must agree with
both radians and degrees. This covers positive turns below 180 degrees.
Unverified supplementary, opposite and degenerate cases remain outside
the rule. See [operand order](../../../../Gotchas/Research/Offline/DirectedAngleSlots.md).

[Replay evidence](../../../../../re/automation/Acceptance/RadialSource/LineAngles.json)
covers 3,214 constraints across 58 parts. 37 of 53 angular pairs acquired
ordered line references and the angle kind. All 37 matched an independent
complex phase calculation. No unrelated sketch fields changed. Two reader
process checks passed and six mutations failed to bind. The paired job
retained exit 3 with 104 unresolved entries. Native qualification remains open.
