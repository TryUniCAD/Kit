# Fusion campaign capture bindings

The catalogue capture workflow adds eight Fusion feature bindings from written recipes.
These bindings author research controls and collect native evidence.
They do not add production reader or writer support.

The bindings cover holes, chamfers, rectangular patterns, circular patterns, mirrors, moves, scales and face offsets.
Each binding validates its parameters before native document creation.
Unsupported variants and changed compiled programs fail explicitly.

Use the selected cases and procedure in the [research guide](../../../../re/CadCampaignFusionBuilders/README.md).
The guide states the supported domains and evidence modes.
The linear pattern accepts two or three instances at the written spacing.
Its three-value grid fails explicitly.

The existing capture flow retains controls, independent processes, parameter edits, restoration, archive hashes and reopened edit measurements.
New observations include native feature definitions, parameter dependencies, body bounds and the authoring API ledger.
Independent formulas check volume and center of mass.

Offline verification used Python 3.14.6 and the real catalogue CLI.
It prepared the eight feature scopes and checked atomic refusals before native execution.
The [task register](../../../../re/CadCampaignFusionBuilders/Register.json) retains the remaining evidence requirements.
Native capture, complete decoding and CAD acceptance remain unverified.
The parent campaign owns the native host and global planning records.
No production conversion support is claimed.

The first native hole/chamfer pilot passed both control measurements but failed while tracing a seed parameter.
`ModelParameter.valueType` was incorrectly interpreted as `ValueInput.valueType`.
The trace helper now selects the exact `ValueInput` object type.
The original failed native report remains in the parent campaign evidence.
Fresh native verification remains required.
