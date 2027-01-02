# Route outstanding experiments

AUTO-03 belongs to Codex on the #1048 research stack. The exit condition is a
budgeted request and a verified training return for the same gap. This requires
a registry with experiment intake and a configured decision worker.

Enable the existing [experiment queue](../GapExperimentQueue.md). Incomplete
controls use the ranked recipe. Missing primitives use the identified candidates
or the ranked recipe. The queue also checks [typed inserts](PinnedInsertRoutes.md).
A draft without a match or owner assignment enters Queue.json as needs_builder
with the report path and digest. After reviewing a builder, map that row's root
to its recipe name in the optional experiments.primitive_routes object. Restart
the supervisor with the updated configuration. The registry must still compile
both cases with a driving edit and an inch control. No draft grants permission
to capture.

Each recipe costs two cases. Only the training roster returns to its originating
gap. Changing a fallback route invalidates a return only when the draft used it.
Ranked recipes and worker-selected controls retain their original request. A completed worker can
still have an open gap. A completed set of controls requires no new capture.

Source review followed the decision report through request compilation, registry
intake at a3719481d8, reservation checks and roster admission. No local tests or
native captures ran. End-to-end evidence for these additional routes is pending.
