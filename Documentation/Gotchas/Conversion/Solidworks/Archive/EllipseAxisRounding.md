# Recomputing a measured ellipse axis can change the archive

A direction that displays as −41.25° may appear safe to reconstruct with sine and cosine. On Windows 11 with CPython 3.13.0, evaluating the cosine of that angle in radians gave `0.7518398074789774`. The [authored X component](../../../../../tests/Convert/Solidworks/EllipseWriting/MakeEllipseDoc.py) is `0.7518398074789775`. The Y component was unchanged. These are distinct valid inputs to the writer.

At [c100d3b10586](https://github.com/TryUniCAD/Kit/commit/c100d3b105864d4810c8360c3960ba6ab770a9a3) the angle-based edit of EllipseFrontB failed the exact archive measurement. Passing the design's original unit direction reproduced [both measured ellipses](../../../../Changes/Commands/Parts/SolidworksConicProfiles.md#evidence). Preserve the full signed vector across JSON editing. Leave the measurement comparison exact. A newly specified angle can require a new measurement.
