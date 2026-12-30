# Finish lengths have their own fields

A generic length is not enough to identify an extrusion extent.
Shell thickness and chamfer distance are also lengths. Mapping an absent
termination code produced the literal value `native:None` and an invented
direction multiplier for both features.

Read the owning finish dimensions instead. Run07 and Run11 show that
keyword display values can round a feature-owned D1. Compare its
named metre scalar, exact copy inside the feature and display precision.
A chamfer family code can also cover an angle-distance measurement.
Require its own saved angular dimension before claiming that mode.

See the [decoder change and evidence](../../../../Changes/Research/Readers/SolidWorks/Finishes/FinishDimensionOwnership.md).
