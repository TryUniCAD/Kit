# Hole cache closure needs reciprocal ownership

Complete reference closure does not prove that cached geometry belongs to its declared source role.
The original strict hole checks accepted inconsistent serializer links and support-face ancestors despite matching local geometry.

A cache serializer must point to the component's cache collection, and that collection must point back to the serializer.
The serializer's passive generator must retain its separate ownership role.
A reference to the live body collection does not satisfy this cache ownership contract.

A selected face root also has an owning shell, lump and body.
Check every backlink and forward link in that chain.
Reject additional shells, lumps, wires and nonidentity placement before interpreting the face in document coordinates.
Following references alone can consume a translated ancestor without applying its transform.

The final journal body must retain the physical handle owned by the serializer and predecessor body.
Its unchanged face tags and measured volume do not prove that handle identity.

[The public archive checks](../../../../../../tests/Convert/Integration/Fusion/HoleStrict/HoleOwnershipTests.py) retain valid framing while changing each ownership claim.
They require controlled rejection through the public SDK.
