# Guard optional feature text in ordinary Config-0

The ordinary SOLIDWORKS part configuration codec asks the direct sheet-metal master to use a zero `has_f1e8` flag and omit `f1e8`. The shared concrete layout checks the modeled fields before writing the inherited feature and checks the parsed fields before publishing the direct master. The writer also refuses a supplied value with a zero flag, which would otherwise drop that value.

A fresh process replays all 26,055 Config-0 bytes of the disclosed CircularProperties input and preserves its map at counter 122. The separate authored configuration retains all 22,977 bytes, the same direct-owner span and map counter 95. Six optional-text refusals exercise both SDK directions and preserve exact output for the valid model. The existing complete configuration tests run these checks through the queue suite. [Measured scope](../../../../../re/solidworks/records/OrdinaryPartConfigGraph2026.md#direct-master-optional-text)

The authored variation verifies wire consistency. Wider inherited field qualification requires an independent reserved native witness. Populated masters and fresh native CAD acceptance have separate evidence requirements.
