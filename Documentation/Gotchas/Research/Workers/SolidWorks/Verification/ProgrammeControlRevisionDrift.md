# Checkout revision drift must not block draining controls

Expected: pause and stop can drain an existing programme after its source checkout advances.

Actual: the shared source-revision check ran before control marker publication. It rejected both controls while the running chunk checked revision drift only before starting another chunk. The operator could not request prompt draining through the documented interface. [The blocking review](https://github.com/TryUniCAD/Kit/pull/468#pullrequestreview-6204343713) records the affected path.

Validate plan schema and source-root identity before accepting controls. Write pause/stop markers before comparing current HEAD with the saved revision. Keep revision equality mandatory for start, resume and every new chunk, retain the original plan bytes, and never convert a stop request into resumed work. Real Git/process compatibility checks exercise both controls and subsequent resume refusal without CAD.
