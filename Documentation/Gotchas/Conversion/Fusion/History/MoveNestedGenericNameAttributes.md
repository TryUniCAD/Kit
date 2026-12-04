# Move adds nested generic-name attributes

A translated face can retain a valid face-owned generic name while that attribute itself owns another generic-name attribute. The ordinary prism reader correctly refuses its former expectation of a null nested-attribute pointer. Treating the pointer as a corrupt face owner loses a faithful Move projection; silently dropping arbitrary attributes would lose native information.

In both measured Move controls, the feature's own start/end history states expose six original face names before the operation and the same names after it. Each final face-name attribute additionally owns one exact, fully consumed nested counted term: empty name, label zero, one integer component and zero trailer. That component is 303 in these controls. It is a transform-stage generic-name component; no equivalence to feature object 304 is established.

`Moves/MoveAsmNames.py` validates six distinct reciprocal attachments, exact typed term grammar and a common component identity distinct from the original source-name components. It retains all nested tokens and original archive bytes in document provenance. Only a separate immutable validation view removes those accounted pointers before the unchanged prism checks. Malformed owners and mixed components retain native history with `fusion.move.unsupported`.

Evidence: [semantic report](../../../../../re/CadCampaign20261204/FusionMoveSemantics/Evidence/SemanticReport.json) and real saved archive cases in `tests/Convert/Api/MoveNativeTests.py`.
