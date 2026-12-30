# Parts without a saved body read their steps from typed records

A part that Kit generates has no saved body. If such a part has more than one step, the reader now takes these facts from the typed feature records:

- The support plane of each sketch. Before, a sketch on the Right Plane was reported on the Front Plane.
- The body that a through-all cut changes. The cut now depends on the step that made this body. Before, it depended on the previous step.
- The first boss is `create`, not `join`.

A through-all cut in the same direction as the sketch normal is now a `through_all` extrusion that is not reversed. This also applies to saved parts. Before, this cut was a native feature without a neutral definition.

## Limits

- A part with a saved body does not use the typed records for these facts.
- If one record cannot be read, the reader keeps the previous result for the complete part.

## Distance chamfers

The reader now shows a distance chamfer of such a part as a neutral chamfer. It takes the mode, `D1` and `D3` from the live dimensions.
It also shows two selections with model points: the middle of the edge, and the middle of the face that sets the direction of `D1`.
A chamfer with two distances was a native feature without a neutral definition before.
A sketch that has only lines, without relations or sizes, now has exact line geometry in a part with more than one step.

The points need one forward blind boss with straight sides that made all four faces of the edge. Other chamfers keep the previous result.

## Sweeps

The reader now shows a circle sweep of such a part as a neutral sweep with its section sketch and its path sketch.
Before, the sweep was a native feature, the path was on the wrong plane, and the reader added a circle that was not in the part.

These facts now come from the typed records:

- The path arc: its centre, start, end and radius.
- The relations of the path: fixed point, vertical, horizontal and radius.
- The fixed centre of the section circle.
- The density of the part, as the body parameter `Density`.

The reader does not calculate the swept solid.

## Open shells

The reader now shows a shell of such a part as a neutral shell. It takes the wall from the live dimension `D1`.
It also shows the removed face as `face:0` or `face:1` of the boss that made it: the start face or the end face.

This needs exactly one removed end face and the known inward mode. Other shells keep the previous result.
