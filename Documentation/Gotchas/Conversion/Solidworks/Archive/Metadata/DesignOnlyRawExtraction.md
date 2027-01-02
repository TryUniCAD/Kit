# A raw extraction flag can hide a design-only revolution

With `include_brep=False`, the native part reader skips body payload loading. A caller can also set `extract_raw_brep=True` through the adapter. At [the earlier revision](https://github.com/TryUniCAD/Kit/blob/396fe177381b1c7078125577c5ed459e01950851/src/convert/adapters/solidworks/Core/Adapter.py#L634-L646), that second flag skipped the principal revolution proof even though there was no raw extraction. The provisional sketch could retain the wrong support. Strict reads could also miss changes to the archive.

For a native part with body loading disabled, clear the raw request on an immutable copy of the options before dispatch. Preserve the original caller options. A read with body loading enabled retains its existing raw extraction behavior.

The [archive cases](../../../../../../tests/Convert/Solidworks/RevolveSolids/RevStreamTests.py) compare the authored Right and Top transforms and the design history. Both a changed biography and an extra partition must fail strict reads with this option pair. See the [reader limits](../../../../../Changes/Solidworks/Inspection/Parts/Curves/PrincipalRevolveSolids.md).
