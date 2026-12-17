# uv local source cache invalidation

A changed local dependency can appear installed while uv reuses a wheel built from older source. By default uv observes the package metadata files and the existence of a `src` directory, not every source file. Changing source alone therefore does not guarantee a rebuild. See [uv caching](https://docs.astral.sh/uv/concepts/cache/#dynamic-metadata).

The policy-sentry fork includes its hash manifest in `tool.uv.cache-keys` alongside the default metadata inputs. Every reviewed source change updates that manifest, and the repository integrity checks reject mismatched source. An isolated uv 0.12.5 environment and cache confirmed that a source and manifest update reinstalls the changed package while its version and package metadata remain unchanged. The cache key does not itself verify source integrity.
