# Planning input review capacity

The full-source reviewer accepts `Documentation/Planning/Links.json` up to 200,000 bytes. Other source files retain their 160,000-byte limit. This permits exact review and reconstruction of the growing planning input while keeping the complete source in the existing 900,000-byte context budget. Oversized, missing or omitted inputs still prevent complete coverage; generated views require exact trusted reconstruction.

This change is adapted from [PR #601](https://github.com/TryUniCAD/Kit/pull/601). On this branch, the reader accepted the complete 161,157-byte committed planning input. The full generated-coverage process and current-head CI still need to pass.
