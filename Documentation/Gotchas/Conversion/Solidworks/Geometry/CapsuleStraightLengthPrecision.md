# Converting capsule joins back to metres can shorten a valid edge

A profile with a 0.02 m radius, a horizontal straight length of `2**-25` m and a right centre at `0.512 + 2**-47` m meets the [precision requirement](../../../../../src/convert/adapters/solidworks/Archive/Construction/Capsules/Neutral/CheckCapsule.py) exactly. The right X coordinate loses a floating point step when divided by 0.001 and multiplied by 0.001. The resulting straight length falls below the threshold even though the depth edit never moved a sketch point.

At [the earlier revision](https://github.com/TryUniCAD/Kit/blob/b39496ede2e31e2ceac539919f725f363f7d4bef/src/convert/adapters/solidworks/Core/Preparation/Capsules/ReadCapInput.py), the editor validated this second conversion. The same issue can affect subsequent depth changes and preview.

Validate the six stored metre pairs and derive the exact public millimetres and arc intervals from them. Require equality with the editable sketch. Check tangency in metres, retain the original projection and archive comparisons and use the public coordinates to build the preview. Neither the precision bound nor the depth floor changes.

The [depth cases](../../../../../tests/Convert/Solidworks/CapsuleEdits/CapsuleDepthTests.py) include the translated short edge through design and full reads with each compressor. See the [editor limits](../../../../Changes/Commands/Parts/SolidworksCapsuleDepth.md).
