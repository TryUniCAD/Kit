# Bind generated reader guards to the final operation

AUTO-4b is owned by Codex and follows #1050. Use the existing
[rule-to-reader command](RuleToReaderPatch.md) with a validated
[typed operation](TypedReaderConditions.md) record. No switch or store
migration is required.

The generated adapter collects the join count and class from the completed
native model. It leaves the original midplane proof separate. A typed rule
must match both the surveyed class and the reader's actual class. The
primary end mapping updates both the feature and the length attributes
only when they still report the matching unresolved token.

Replay requires the same operation owner, family, operation code and schema.
A replacement must match the specific code on the original operation.
A value from another branch of the same rule is refused. Unrelated values,
stops and the complete part roster must remain unchanged.

## Process coverage

The shared process scenario CheckTypedReader.py takes --reader-revision
and --output. It temporarily removes the known blind mapping from two
disposable readers. It uses the two-direction fixture's second end as a
condition for restoring its first end, then compares the result to the
untouched reference read for both the YZ and inch saves. Offset and thin
wall controls must keep their prior reads. Unsupported fields, a boolean join count, an unknown
code carrier and a list schema must be refused.

The scenario exercises the emitter and replay comparison. It cannot grant
a knowledge-store verdict, promote a rule or establish native acceptance.
The control roster is limited to ExtrusionPrimary and excludes B-rep and
tessellation. Source review followed NativePartModel through WithTypedNative,
BuildExtrude and LengthAttrs. The authorized offline scenario passed against
reader d704f577e257a4e1d5a54840a19c1f41da339e6d. The initial expectation
incorrectly grouped the inch save with unrelated controls. The
[fixture manifest](../../../../../re/solidworks/Fixtures/ExtrusionPrimary/Manifest.json)
identifies it as the same two-direction design. The corrected run required
both saves to match the reference and both unrelated reads to remain
identical before and after generation. All four unsupported conditions
were refused. See the [receipt](../../../../../re/automation/Acceptance/TypedReaderScope/Receipt.json).
No knowledge-store rule was promoted. No local CI, CAD or model calls ran.
