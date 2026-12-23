# Feature kinds need a canonical member and alias

Adding only `KMove = "move"` causes `KeyError: 'KMove'` when the existing wire enum iterates. Its compatibility filtering removes K-prefixed aliases from the member map while enum iteration retains canonical member names. The established declaration pattern is `MOVE = "move"` plus `KMove = "move"`; changing the enum base would affect every feature kind.

Adding a kind also activates FreeCAD's exhaustive unsupported-type inventory. The Move entry is explicitly an empty frozen set. This preserves exhaustiveness and writer refusal; it does not supply a Move writer.

Standalone package import, real native Move reads and complete interchange JSON roundtrips exercise this boundary. The preexisting `FeatureKind` class exceeds the declaration splitting baseline (45 logical lines); the two necessary members make 47. This existing class structure is retained, and the changed count is reported without a suppression or unrelated enum refactor.
