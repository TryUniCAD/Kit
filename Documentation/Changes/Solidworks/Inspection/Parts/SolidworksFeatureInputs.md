# SOLIDWORKS feature inputs

The part reader exposes the selected face owner for supported face-backed sketches and Delete Face selections.
It also links an extrusion to its saved end plane and places a consumed hole sketch before the hole in the timeline.
Feature references require a saved feature record before the reader resolves them as model inputs.

Open the part through the existing SOLIDWORKS reader and inspect `feature_timeline` for the resulting input IDs.
Face and plane links require the supported local reference layout.
The [feature input evidence](../../../../../re/solidworks/records/FeatureInputOwnership.md) records the offline checks and layout limits.
