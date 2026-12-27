# Verifier edits can invalidate a frozen direction plan

A synthetic freeze can pass while the committed direction plan refuses
preparation. Adding a provenance option to OperationFields.py changed a
pinned implementation digest even though the predictor did not use it.
Check the actual committed plan before native launch. Keep extra receipt
processing in the verifier and preserve the original implementation and
split pins. See [the reproduction and fix](../../../Changes/Research/DirectionComparison/FrozenDirectionVerifier.md).
