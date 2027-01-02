# The raised boss depth includes the plate

An end value of 17 mm on a 12.5 mm plate might look like a 17 mm increase in height. The [generated graph](../../../../../../re/solidworks/measurements/2026/GeneratedJoinedSolidsClassic01.json) instead has two sketch owners on the same datum. The 17 mm value is the final height above that datum. Only 4.5 mm is visible above the plate.

Preserve each absolute depth on its own D1. Apply the two depth and footprint changes together before checking the new end order and clearances. Compute the additional volume and moments from the exposed height alone. The [combined edits](../../../../../../re/solidworks/measurements/2026/GeneratedJoinedEditsModern01.json) also move the two outlines beyond the original footprint.
