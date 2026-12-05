# A success exit became a sensitive conditional action

The planning verifier bound its manifest to a caller-supplied digest before parsing it. Its empty-planning branch then used `process.exit(0)`.
The JavaScript security scan reported the manifest-controlled condition as guarding a sensitive success action.

The verifier now handles empty planning inventory explicitly and finishes normally after validation. Unexpected proof outside that inventory refuses.
Existing nonempty planning proof, reconstruction, input delivery and identity checks remain unchanged. No security rule or classification is suppressed.
Actual process checks retain scoped approval without planning changes, inline and paged planning proof, tampered inventory refusal and retained blockers.
The [original finding](../../../../../re/ReviewerSourceCompleteness20261205/Evidence/ScopedPlanning/CodeqlReported.json) identifies the exact rule and flow.
