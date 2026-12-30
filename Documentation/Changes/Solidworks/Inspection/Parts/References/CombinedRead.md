# Combined SOLIDWORKS sketch and plane replay

SW-AUTO-PIPELINE combines #723, #724 and #728 above #725. Use the existing pinned SOLIDWORKS research reader. No new flags are required. Run the plane verifier on the output directory to check retained feature ownership.

Compared with `0cfbfbc5302be42e6ea87074058a6e0509998f11`, the offline sketch projection at `899f91dc63240b016d5ae9dc2a3b15f2fe1bc8c3` retained all 748 sketch, 12,774 entity and 3,174 constraint identities across 58 pinned parts. The changed geometries comprised 101 points and 27 lines. Six distance constraints gained two references each, five lost unsupported pairs and two changed pairs. All other constraint fields were unchanged.

The focused reader, projected locale and resolved origin process checks passed 25 cases. The pinned example part retained document SHA-256 `3649da5ce43edbfb121043cea73edbb93bd7e1bd2e5d5d5c2cdab950c851a65c`. Three plane observations passed the verifier. All 188 unresolved findings remain. This replay establishes bounded research behavior only. External ownership, complete portable semantics and native acceptance remain open.
