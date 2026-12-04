# Proposed native hole projection boundary

This is a proposal, not claimed production ownership or implemented support.

The three measured files prove the live parameter and topology relationships in [README.md](README.md). Their complete feature intent cannot fit the current `src/interchange/Features/FeatureKinds.py::HoleFeature`, which retains diameter, depth and end condition but no point, direction, tip binding or support reference. Preserving only the body shape or substituting an extrusion would lose hole intent.

A future bounded production implementation would need these explicit boundaries:

| Proposed path                                                    | Responsibility                                                                                                                                        |
| ---------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `src/interchange/Features/FeatureKinds.py`                       | Preserve actual hole position, physical direction, tip binding and support/termination intent with compatibility considered before changing the model |
| `src/convert/adapters/Fusion/Native/Holes/SelectHole.py`         | Close feature/order, body, component, serializer and before/after state ownership                                                                     |
| `src/convert/adapters/Fusion/Native/Holes/ReadHoleParams.py`     | Read exact reciprocal model/user bindings, literal tip and current tool dependency stamps                                                             |
| `src/convert/adapters/Fusion/Native/Holes/ReadHoleSupport.py`    | Resolve actual typed body/face recipes, complete adjacency and UV frame without coordinates as identity                                               |
| `src/convert/adapters/Fusion/Native/Holes/CheckHoleGraph.py`     | Check the complete claimed graph, constraints, fields and auxiliary state; refuse unsupported domains                                                 |
| `src/convert/adapters/Fusion/Native/Holes/CheckHoleBody.py`      | Independently rebuild and compare the hole body and snapshot from decoded intent, retaining complete native ownership proof                           |
| `src/convert/adapters/Fusion/Native/Holes/ProjectHole.py`        | Produce a native hole history step, complete neutral selections and parameter dependencies while preserving source state and writer refusal           |
| `src/convert/adapters/Fusion/Native/Projection/ProjectVendor.py` | Dispatch only the fully checked hole boundary                                                                                                         |

Promotion also needs maintained public real-archive integration through the existing complete-suite planner and source-bound checks for every model/serialization path actually changed. This research command is not such production integration.

Before claiming that implementation, resolve the source seed's actual underconstrained sketch representation, complete auxiliary/attribute graph, snapshots, general flip/inside controls and same-family held-out acceptance. The root may authorize narrowly bounded additional native contrasts; this child has neither launched CAD nor changed shared production paths. Native generation/writer acceptance remains a separate prerequisite.
