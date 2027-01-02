# Shared read rule application

`RunRuleReplay.apply_fields(rule, binding, source, source_hash, document)` applies a reviewed read binding to a strict document.
Pass a binding from `bound(rule)`, the exact source as a `Path`, its SHA-256, and the decoded document for that source.
The caller selects the current rule and verifies its pins and the finished read.

The helper runs the pinned entry in a separate process and checks that every field belongs to one active feature.
It checks the source conditions for that feature and compares the document's container version and archive generation with the source.
It returns the copied document, field evidence rows, and names of conflicting fields.
The copy fills missing values and preserves existing values.
The caller must inspect conflicts before using the copy.
Standalone replay still publishes its overlay and rankings under the existing store and gate checks.

Extrusion direction application requires a forward source direction and a forward neutral reversal flag.
See [reversal in extrusion direction bindings](../../../../Gotchas/Research/Readers/Rules/ExtrusionDirectionBindingReversal.md).
The helper accepts read bindings only.

## Verification

A synthetic process smoke check used the pinned observation subprocess with an authored JSON source and substituted source survey records.
It verified added, agreeing, and conflicting values and preserved the input document.
It also verified refusals for a wrong owner span, version, or schema, four reversal cases, and a write binding.
The standalone command displayed its existing options with `--help`.
The smoke check establishes application behavior on synthetic data only.
