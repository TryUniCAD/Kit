# Sketch polygons are stored as circular patterns

A sketch polygon has no record of its own. SOLIDWORKS saves it as an `sgCircularPattern` with `is_polygon` set, plus one `sgCircularPattCon` link per side. A genuine circular pattern uses the same record with `is_polygon` clear.

- Check `is_polygon` before treating the record as a user pattern. A polygon has no seed entity and a null `cnt_dim`.
- Both records are inline. They carry no object tag, unlike the tagged `sgArcLenDist` and `sgSlot_c` objects in neighbouring arrays. Reading them as tagged objects fails.
- Adjacent null handles in the pattern record look the same in the bytes. Only the loader's read order tells them apart, so a completed walk does not prove those field names.
- Several link fields never changed in the measured saves. Do not infer their meaning from a passing walk.

See the [change record](../../../../Changes/Solidworks/Archive/Sketches/SavedSketchPatternRecords.md) for the evidence and limits.
