# Cold publication reads the configuration grammar during readback

A write can read its regenerated archive to check the edited model. Loading
`RootLayout.json` inside that readback triggered the file access guard in
[merge queue shard 26](https://github.com/TryUniCAD/Kit/actions/runs/53276848251/job/164990629714).
This can also happen when the writer is about to refuse an unmeasured archive.

Load the immutable grammar bytes when the configuration module imports.
Parse fresh tables for each read so changes to a table stay local to that read.
Keep the file access guard active throughout both public write paths.

Run `python -IB re/solidworks/EncoderBoundary/CheckQualifiedPublication.py --root .`
from the checkout. The four cases exercised 32 guarded calls with zlib-ng
and 16 with zlib 1.3.1 on Windows. Both runs recorded zero external accesses
during writes and zero native launches.
