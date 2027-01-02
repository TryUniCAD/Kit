# Assess an entire part set

AUTO-06 belongs to Codex after #1050. Use the existing whole-part command
with a separately trusted manifest pin. The kit.part-set.v1 manifest contains
revision, before and after ranking references, and a parts object keyed by
each original SHA-256. Values are path and sha256 references to
[whole-part manifests](WholePartEvidence.md). Every child regression audit
must reference the same two complete rankings. Keep supporting files inside
each child directory. Unchanged control parts may start without gaps.

The final ranking, manifests and current intake must agree exactly. Missing
parts, reused outputs or native sessions, lost features, reduced coverage and
body differences block the entire set. Inspect blockers by original hash,
comparison.parts and each child's checks. The command accepts ordered,
disjoint planar solids with linked design bodies and complete topology.
Ambiguous links, unsupported geometry and reordered bodies can stay blocked.

Source review traced each body from its regions through oriented shells
and face uses to edges and vertices. Every original, output and driving edit
requires body measurements. No multi-part native acceptance run or local
tests were performed.

Run CheckPartSet.py in re/automation/InferenceGrid/Authoring/Independent
for the standalone simulated CLI scenario. It pairs a repaired part with a
two-body control. The intact set must pass. Losing the second body must
hold the set and report the original hash and both counts even when the
first part still passes. Moving only the second body by 5 mm must also
block acceptance and identify index 1 even though both counts and total
volume stay unchanged. The final variant removes the repaired part's
manifest while retaining the body loss. Both original hashes must appear
in the blockers. Review of the decision path confirms that missing
manifests and comparison errors block acceptance while other supplied
children still undergo assessment. The simulated scenario is pending
execution and cannot attest to native usability.

The existing merge-queue suite discovers CheckPartSetRegression in
[IndependentRuleTests.py](../../../../../tests/Research/Inference/Scope/IndependentRuleTests.py).
It uses the research process runner to invoke CheckPartSet.py and checks
the four JSON verdicts. This adds no CI job or CAD dependency.
