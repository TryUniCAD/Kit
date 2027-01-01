# Open shell writer with shared reader fields

The SOLIDWORKS part writer can now prepare one rectangle block with one open shell.

**This part is not published yet.** SOLIDWORKS has not measured it, so `write_document` refuses it.

## Scope

The neutral part must have:

- one unconstrained rectangle boss on the Front Plane, forward and blind, in millimetres, with a driving depth `D1`
- one shell after that boss, with `outward` set to `False` and one driving wall `D1`
- one selection: `face:1` of the boss. This is the end face, which the shell removes
- the configuration `Default`

The wall must be smaller than the depth, and smaller than half of the width and of the height.
The writer refuses every other input before it writes. This includes a closed shell, a different removed face and an outward shell.

## Reading

The reader now shows such a shell as a neutral shell with its wall, its inward direction and its removed face.
Before, it was a native feature without a neutral definition.
A shell with more removed faces, or with a face that is not an end face, keeps the previous result.

## Shared fields

The writer uses the reader definitions for the shell and its removed face. It has no second list.
The constructors come from [PR #252](https://github.com/TryUniCAD/Kit/pull/252).

## Evidence

- Three parts equal the offline generation record of PR #252, byte for byte, with stock zlib 1.3.1.
- Two parts with new sizes, positions and names read back correctly.
- Each part was generated twice with the same bytes.
- 14 refusal checks pass.

See the [field record](../../../../re/solidworks/records/OpenShellWriter2026.md) and the [native batch](../../../../re/solidworks/records/PartWriterNativeBatch2026.md).

## Limits

- An offline readback is not native acceptance.
- The [strict reader](../Inspection/Model/SolidworksGeneratedShellSolid.md) derives the solid for an exact match. Use `include_brep=False` for the design alone. Regeneration after a read is limited to internal preparation until a matching native measurement exists.
