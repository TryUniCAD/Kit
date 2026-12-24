# Keep rejected sketch origins out of generic dimension references

The pinned SOLIDWORKS reader now reserves matching dimension operands for
strict origin validation before generic point lookup. A malformed origin
cannot supply a dimension through this fallback. No new options are needed.
See the [wrapper limitation](../../../../../Gotchas/Research/Offline/OriginProxyFallback.md).

At 7ef38dcddb2a660e213276a5e2330d65aa3ceac0 all 97 process and integration
checks passed across SwReaderTests, InchIndex and SketchReader, including
15 resolved origin cases. All 58 serialized sketch sets matched the
[paired read baseline](UnifiedPoints.md). The final formatting pass wrapped
one call. Black, steering, Pyright and Mypy passed on 32 changed Python files.
This evidence covers offline reader behavior only.
