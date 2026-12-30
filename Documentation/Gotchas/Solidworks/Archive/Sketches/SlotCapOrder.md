# Slot cap order does not give the axis direction

An `sgSlot_c` record lists six members: the axis, a point on it, two sides and two caps. In the measured straight slots the first cap sits at the axis start. In a three point arc slot it sits at the axis end.

Do not derive the start or end cap from member order. Match each cap arc's centre to the axis end points instead. The field names `cap_first` and `cap_second` record storage order only.

`type` was 0 for straight slots and 1 for arc slots. `length_type` was always 0, so its meaning is unmeasured.

See the [change record](../../../../Changes/Solidworks/Archive/Sketches/SavedSketchPatternRecords.md) for the evidence and limits.
