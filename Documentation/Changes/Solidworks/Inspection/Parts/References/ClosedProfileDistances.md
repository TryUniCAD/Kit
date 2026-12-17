# Closed profile distance references

The SOLIDWORKS reader resolves a saved parallel line distance when an operand
is emitted as a closed profile edge. It uses the decoded line handle slots and
the source spans of the published edges. Both lines must agree with the saved
perpendicular distance before the reader publishes the references.

The pinned 58-part comparison added five distance bindings in saved operand
order. It preserved the previous geometry, constraint kinds and values.
The reader still holds 724 unbound distance rules. This change does not
establish native edit propagation or conversion acceptance.

[Field and verification evidence](../../../../../../re/solidworks/records/ClosedProfileDistances.md)
