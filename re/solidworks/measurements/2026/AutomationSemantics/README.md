# Native saved edit readback observations

Three vendor-saved P03 edits were retained during this task on SOLIDWORKS executable build 34.4.1.1011.
The independently measured source has SHA-256 db1390476325f5817e6f80fb4067a3c6df5cc063315604c133ccbeaafdeac357.
The width, height and depth each increased independently by ten percent; the source was restored between saves.

The linked tests/CliResearch/NativeVerification/SolidWorks/Evidence.json records every saved archive hash and measured snapshot hash.
These are research and process-regression fixtures, not writer inputs or publication evidence.

## Confirmed reader dispatch findings

The full configuration graph consumes each saved configuration without missing or provisional schemas.
The narrower ordinary configuration map rejects the saved block scene state before reaching the profile.
Seeding the existing inline profile reader with the complete configuration graph map preserves the resolved base counter and object/class aliases.
The unchanged inline reader then consumes the complete rectangle, exact datum, origin proxy, dimensions, contour and terminal boss.
That restores the exact active-body association and independently measured volume and centroid.
No unknown sketch grammar was guessed or accepted by skipping bytes.

Width and height edits exposed a second confirmed issue: public decimal projection yields 44.0 mm while multiplying the identical owned binary metre value yields 44.00000000000001 mm.
Exact scalar offset and original metre-value checks still establish ownership.
Corroboration now permits at most one floating conversion step and does not change native comparison tolerances.

All three saved snapshots compare with zero semantic gaps after these corrections.
Fresh complete native verification and current-revision CI remain separate evidence.

SavedPolygon.SLDPRT is a separately retained native depth edit of the generated seven-line polygon.
SavedPolygonBinding.json records its complete typed configuration, body ownership and stale-boundary rejection evidence.
It exposes the saved-layout versus manager-suffix difference independently of rectangle-only parsing.
