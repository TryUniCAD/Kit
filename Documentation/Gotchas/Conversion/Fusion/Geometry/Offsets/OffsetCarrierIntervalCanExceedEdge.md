# Offset straight carriers can retain wider parameter intervals

## Expectation

A planar prism edge has exactly the same parameter interval as its straight carrier.

## Actual behavior

The offset baseline retains a wider bounded straight carrier after the physical edge changes. The edge's two parameters still evaluate to its owned vertices and remain within the carrier interval. The fixed prism cache check requires equal intervals and refuses the otherwise consistent offset body.

## Workaround

Keep the fixed prism profile unchanged. The dedicated offset checker resolves every generated face and edge name and its complete incidence. It uses the typed journal line validator to require finite endpoint evaluation and carrier containment, and separately checks all generated planar boundaries. A wider carrier is not permission to accept an out-of-range edge or a mismatched vertex.

The [offset evidence](../../../../../../re/CadOffsetFaceStrict20261205/Verification.json) records the source digest and actual verification. This observation does not qualify additional offset variants or native output.
