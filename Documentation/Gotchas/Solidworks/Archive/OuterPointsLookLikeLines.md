# Outer sketch points look like lines

A sketch point that refers to geometry outside the sketch, such as `Point1@Origin`, stores an `sgExtEnt_c` object inside its point record.

A byte scan can read part of that object as two line ends. In the measured saves the false ends are `(17768, 29816)`. As bytes they are the letters `hExt` from the class name `moSketchExtRef_w`. A later point in the same save has a class tag there instead of the name, so the false ends differ or are missing. The scan published such a point as a native `line` or `reference`.

The outer object starts 35 bytes after the point marker. Use the decoded point table to decide the kind. Accept the outer point only when the marker offset, the native id, the owner feature, the point slot, the position and the saved label all agree.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedReaderStops.md) for the evidence and limits.
