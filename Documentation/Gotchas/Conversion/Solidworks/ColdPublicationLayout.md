# Cold publication reads the configuration grammar during readback

A write can read its regenerated archive to check the edited model. Loading
`RootLayout.json` inside that readback triggered the file access guard in
[merge queue shard 26](https://github.com/TryUniCAD/Kit/actions/runs/53276848251/job/164990629714).
This can also happen when the writer is about to refuse an unmeasured archive.

Moving the read to module import then failed the
[plain writer compatibility check](https://github.com/TryUniCAD/Kit/actions/runs/53278355764/job/164995112324).
That worker permits Python imports but rejects data files during startup.

The [#976 revision](https://github.com/TryUniCAD/Kit/commit/2443bbfc6663011e1189a97af7c9b3acc103e0bd) read immutable grammar bytes on the first configuration decode.
The initial decode primes the cache for the subsequent guarded readback.
That left [first use from JSON](Readers/Measurement/FirstJsonReadback.md) uncovered. Current code builds the same rules in memory.
Parse fresh tables for each read so changes to a table stay local to that read.
Keep the file access guard active throughout both public write paths.

Run `python -IB re/solidworks/EncoderBoundary/CheckQualifiedPublication.py --root .`
from the checkout. The four cases exercised 32 guarded calls with zlib-ng
and 16 with zlib 1.3.1 on Windows. Both runs recorded zero external accesses
during writes and zero native launches.

The plain writer process check also passed for both Skew and Step on Windows.
