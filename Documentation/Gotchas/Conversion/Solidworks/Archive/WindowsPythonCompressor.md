# Windows Python builds can report different compressors at the same version

## Expectation

Choosing Python 3.13.0 for Windows should select the compressor that produced a measured part.

## Observation

On January 1, 2027 the following Windows x64 interpreters reported these values for `zlib.ZLIB_RUNTIME_VERSION`.

| Interpreter                                                                                                              | Reported compressor |
| ------------------------------------------------------------------------------------------------------------------------ | ------------------- |
| [Python Software Foundation 3.13.0](https://www.nuget.org/packages/python/3.13.0)                                        | `1.3.1`             |
| [Python standalone 3.13.0, October 16 build](https://github.com/astral-sh/python-build-standalone/releases/tag/20241016) | `1.2.13`            |
| [Python standalone 3.14.6, August 4 build](https://github.com/astral-sh/python-build-standalone/releases/tag/20260804)   | `1.3.1.zlib-ng`     |

These are interpreter observations only. They do not measure a part or establish that any two compressors produce different bytes for a particular model.

## Workaround

Use the exact interpreter intended for generation to check its runtime.

```powershell
python -I -B -c "import sys, zlib; print(sys.executable, sys.version, zlib.ZLIB_RUNTIME_VERSION)"
```

Record the distribution and compressor alongside the generated digest.
Use the [measured part procedure](../../../../Changes/Solidworks/Construction/MeasuredPartSdk.md) to check the entire file against its receipt.
A matching version alone cannot establish equality.
In the [edit cases](../../../../../tests/Convert/Solidworks/PlainWriting/ColdSdkEditTests.py), `sdk_source_refused` shows the source was refused.
Require `sdk_restored` and both digests before counting a successful edit and restoration.
