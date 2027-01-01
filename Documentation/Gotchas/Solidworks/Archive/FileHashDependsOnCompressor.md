# The file hash depends on the compressor

You can expect the same model, code and creation time to give the same `.SLDPRT` file on each computer. They do not.

Python 3.13.0 for Windows uses stock zlib 1.3.1. Python 3.14.6 uses zlib-ng.
Both give the same ten streams, but the compressed bytes differ. For example, one circle part has 8,403 bytes with zlib and 9,691 bytes with zlib-ng.

A native receipt releases one exact file. A receipt from a zlib file therefore does not release the zlib-ng file.
Compare the streams first. For stock zlib measurements, request [classic compression](../../../Changes/Solidworks/Construction/SolidworksClassicDeflate.md) during generation and regeneration. Otherwise use the compressor that made the measured file, or measure the new file.

`re/tooling/sw2026/CheckCircleWriter.py` prints the compressor with each result.
