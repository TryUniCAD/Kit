# The exact display can be the only inverse of the stored radius

A search over rounded decimals and adjacent floats can skip the unchanged display itself. For the Front offset case with a radius of `0.12517261505126953` mm, division by 1000 differs from multiplication by 0.001. The stored radius divided by 0.001 returns the authored display, but rounding it to sixteen decimal places changes it. Neither neighbour preserves the stored radius.

Try the unchanged display after the preferred rounded decimals and before exploring nearby values. Keep the existing bitwise acceptance predicate. The [archive cases](../../../../../../tests/Convert/Solidworks/OffsetSolids/OffRadiusTests.py) prepare the part in each compression mode and request both reads.

See the [change and evidence](../../../../../Changes/Solidworks/Inspection/Parts/Curves/PrincipalOffsetSolids.md).
