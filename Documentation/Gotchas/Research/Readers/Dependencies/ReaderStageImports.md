# Reader imports can load unrelated format writers

A direct format read is expected to depend on that reader and its shared helpers.
The shared registry imported a FreeCAD format constant through its eager package
initializer, loading FreeCAD's adapter and Fusion helpers during SOLIDWORKS reader
startup. Narrowing a path list without following those imports would incorrectly
exclude executable dependencies.

Use the existing lazy-export facade for the FreeCAD package and fingerprint the
selected reader's import closure, package initializers and data resources. Keep
real cross-format dependencies in the fingerprint. Fusion still reaches shared
SOLIDWORKS code; an unrelated directory name alone is not evidence of independence.

Removing the eager initialization also exposed an import-order cycle when Fusion's
projection bridge loaded before its format root. Initialize the format root first
in the reader adapter. The [bounded delivery and benchmark](../../../../Changes/Research/Controller/SelectiveRetainedReplay.md)
record the actual measured limits and pending process acceptance.
