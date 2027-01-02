# Resolve planar sketch references across legacy and axis records

Run the pinned SOLIDWORKS part reader through the research supervisor and inspect
the sketch entity attributes. Named points carry an external feature and slot.
Temporary axes carry a producer and source location. These links do not select
an assembly occurrence or demonstrate edit propagation.

The integrated reader added two named references and twelve axis references
over #716. All 58 serialized sketch sets matched both supervised reads and
seven CLI checks passed. The retained set contains 140 linked named points and
123 linked axes. See the [revision evidence](../../../../../../re/automation/Acceptance/RadialSource/UnifiedPoints.json).
Native acceptance remains open.
